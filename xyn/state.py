"""Filesystem and integrity operations for one installation root."""
from __future__ import annotations

import errno
import hashlib
import json
import os
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path


MARKER = "xyn-managed"
STATE = ".xyn"
LEDGER = ".xyn/installed.json"
LOCK = ".xyn/install.lock"
BACKUP = ".xyn-backup"
PROTECTED = {".git", STATE, BACKUP, "config.yaml"}


class InstallError(Exception):
    """The requested operation could not be completed safely."""


def relative_parts(name: str, *, internal: bool = False) -> list[str]:
    if not isinstance(name, str):
        raise InstallError(f"Invalid relative path: {name!r}")
    parts = name.split("/")
    if not name or any(
        not part or part in (".", "..") or part.endswith((" ", "."))
        or any(symbol in part for symbol in "\\:\x00")
        for part in parts
    ):
        raise InstallError(f"Invalid relative path: {name!r}")
    if not internal and any(
        part.lower() in PROTECTED or part.lower().startswith((".env", "credential"))
        for part in parts
    ):
        raise InstallError(f"Reserved path: {name}")
    return parts


def checked_path(root: Path, name: str, *, internal: bool = False) -> Path:
    path = root.joinpath(*relative_parts(name, internal=internal))
    if path.resolve() != path or path.is_symlink():
        raise InstallError(f"Symbolic links and redirected paths are unsupported: {path}")
    return path


def file_bytes(path: Path) -> bytes | None:
    try:
        if not path.is_file():
            if path.exists():
                raise InstallError(f"Expected a regular file: {path}")
            return None
        return path.read_bytes()
    except FileNotFoundError:
        return None


def digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def blank_ledger() -> dict:
    return {"version": 1, "targets": {}, "directories": [], "owns_state_directory": False}


def read_ledger(root: Path, targets: tuple[str, ...]) -> dict:
    path = checked_path(root, LEDGER, internal=True)
    data = file_bytes(path)
    if data is None:
        return blank_ledger()

    try:
        ledger = json.loads(data)
        if (
            not isinstance(ledger, dict)
            or ledger.get("version") != 1
            or not isinstance(ledger.get("owns_state_directory"), bool)
            or not isinstance(ledger.get("directories"), list)
            or not isinstance(ledger.get("targets"), dict)
        ):
            raise ValueError("unknown schema")
        for directory in ledger["directories"]:
            relative_parts(directory)

        owned_files = set()
        for target, entry in ledger["targets"].items():
            if target not in targets or not isinstance(entry["files"], dict) or not entry["files"]:
                raise ValueError(f"invalid target entry {target!r}")
            if relative_parts(entry["capabilities"])[-1] != "CAPABILITIES.md":
                raise ValueError(f"invalid capability path for {target!r}")

            for name, record in entry["files"].items():
                relative_parts(name)
                sha256 = record["sha256"]
                if (
                    os.path.normcase(name) in owned_files
                    or not isinstance(sha256, str)
                    or len(sha256) != 64
                    or any(char not in "0123456789abcdef" for char in sha256)
                    or record["marker"] != MARKER
                ):
                    raise ValueError(f"invalid file record {name!r}")
                owned_files.add(os.path.normcase(name))
                prefix = record.get("pointer_prefix")
                if prefix is not None and (type(prefix) is not int or prefix < 0):
                    raise ValueError(f"invalid pointer record {name!r}")
    except (KeyError, TypeError, ValueError, UnicodeError, InstallError) as error:
        raise InstallError(f"Invalid ledger {path}: {error}") from error
    return ledger


def remove_empty(path: Path) -> bool:
    try:
        path.rmdir()
    except FileNotFoundError:
        return True
    except OSError as error:
        if error.errno in {errno.ENOTEMPTY, errno.EEXIST}:
            return False
        raise
    return True


@contextmanager
def state_lock(root: Path):
    folder = checked_path(root, STATE, internal=True)
    created = False
    try:
        folder.mkdir()
        created = True
    except FileExistsError:
        if not folder.is_dir():
            raise InstallError(f"Expected a state directory: {folder}")

    lock = checked_path(root, LOCK, internal=True)
    try:
        descriptor = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError as error:
        raise InstallError(f"Installation is locked: {lock}") from error

    try:
        with os.fdopen(descriptor, "w", encoding="ascii") as handle:
            handle.write(f"{os.getpid()}\n")
        yield created
    finally:
        lock.unlink()
        if created:
            remove_empty(folder)


def _atomic_write(path: Path, content: bytes) -> None:
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".xyn-write-", delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(content)
            handle.close()
            if path.exists():
                temporary.chmod(path.stat().st_mode)
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def _create_parents(path: Path, root: Path, created: set[Path]) -> None:
    for directory in reversed(path.relative_to(root).parents):
        if directory == Path("."):
            continue
        full = root / directory
        try:
            full.mkdir()
        except FileExistsError:
            if not full.is_dir():
                raise InstallError(f"Expected a directory: {full}")
        else:
            created.add(full)


@dataclass(frozen=True)
class Change:
    name: str
    before: bytes | None
    after: bytes | None
    backup: str | None = None


def apply_changes(root: Path, ledger: dict, changes: list[Change], prune: bool = False) -> None:
    """Apply validated changes and publish their hashes only after the writes succeed."""
    ledger_path = checked_path(root, LEDGER, internal=True)
    created: set[Path] = set()
    backup_dirs: set[Path] = set()
    backups: list[Path] = []
    completed: list[Change] = []
    removed_dirs: list[Path] = []

    try:
        for change in changes:
            if change.backup:
                path = checked_path(root, change.backup, internal=True)
                _create_parents(path, root, backup_dirs)
                assert change.before is not None
                _atomic_write(path, change.before)
                backups.append(path)

        for change in changes:
            path = checked_path(root, change.name)
            if file_bytes(path) != change.before:
                raise InstallError(f"File changed during operation: {path}")
            if change.after is None:
                path.unlink()
            else:
                _create_parents(path, root, created)
                _atomic_write(path, change.after)
            completed.append(change)

        owned = set(ledger["directories"])
        owned.update(path.relative_to(root).as_posix() for path in created)
        if prune:
            for name in sorted(owned, key=lambda item: (item.count("/"), item), reverse=True):
                path = checked_path(root, name)
                if path.is_dir() and remove_empty(path):
                    removed_dirs.append(path)
                if not path.exists():
                    owned.remove(name)
        ledger["directories"] = sorted(owned)

        if ledger["targets"]:
            payload = (json.dumps(ledger, indent=2, sort_keys=True) + "\n").encode("utf-8")
            _atomic_write(ledger_path, payload)
        else:
            ledger_path.unlink(missing_ok=True)
    except (OSError, InstallError) as error:
        try:
            for path in reversed(removed_dirs):
                path.mkdir(exist_ok=True)
            for change in reversed(completed):
                path = checked_path(root, change.name)
                if file_bytes(path) != change.after:
                    raise InstallError(f"Cannot roll back a file edited during operation: {path}")
                if change.before is None:
                    path.unlink()
                else:
                    _atomic_write(path, change.before)
            for path in reversed(backups):
                path.unlink()
            for path in sorted(created | backup_dirs, key=lambda item: len(item.parts), reverse=True):
                remove_empty(path)
        except (OSError, InstallError) as rollback_error:
            raise InstallError(f"{error}. Rollback incomplete: {rollback_error}") from error
        raise
