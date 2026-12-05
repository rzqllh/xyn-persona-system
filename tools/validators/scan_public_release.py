"""Public Source Hygiene and Secret Preflight Scanner.

Scans the repository to ensure no private credentials, auth tokens, .env files,
or forbidden keys are present in the project.
"""
from __future__ import annotations

import argparse
import os
import pathlib
import re
import stat
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.validators.sfnt_format import is_valid_sfnt_font

FORBIDDEN_BASENAMES = {".env", "auth.json", "config.yaml", "MEMORY.md", "owner-allowlist.json"}
FORBIDDEN_EXTENSIONS = {".pem", ".key", ".pfx", ".p12", ".db", ".bak", ".log", ".last", ".sqlite", ".sqlite3"}
FONT_EXTENSIONS = {".ttf", ".otf"}
RASTER_SIGNATURES = {
    ".png": lambda data: data.startswith(b"\x89PNG\r\n\x1a\n"),
    ".jpg": lambda data: data.startswith(b"\xff\xd8\xff"),
    ".jpeg": lambda data: data.startswith(b"\xff\xd8\xff"),
    ".webp": lambda data: len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP",
}

SECRET_PATTERNS = [
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("OpenAI style secret", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{24,}\b")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private key content", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
]

ABSOLUTE_PATH_PATTERN = re.compile(r"\b[A-Za-z]:\\Users\\[A-Za-z0-9_\-\.\\]+", re.I)

MAX_SCAN_BYTES = 3 * 1024 * 1024


def _git_release_paths(root: pathlib.Path, git_executable: str) -> list[pathlib.Path]:
    try:
        result = subprocess.run(
            [git_executable, "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
            cwd=root,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
    except OSError as exc:
        raise RuntimeError(f"git ls-files could not run: {exc}") from exc

    if result.returncode != 0:
        detail = os.fsdecode(result.stderr).strip()
        raise RuntimeError(f"git ls-files failed with exit code {result.returncode}: {detail}")

    inventory = result.stdout
    if inventory and not inventory.endswith(b"\0"):
        raise RuntimeError("git ls-files returned malformed NUL-delimited output")

    paths: set[pathlib.Path] = set()
    for raw_path in inventory.split(b"\0"):
        if not raw_path:
            continue
        relative = os.fsdecode(raw_path)
        posix_path = pathlib.PurePosixPath(relative)
        if (
            b"\\" in raw_path
            or posix_path.is_absolute()
            or any(part in ("", ".", "..") for part in relative.split("/"))
        ):
            raise RuntimeError(f"git ls-files returned an unsafe path: {relative!r}")
        if ".git" in posix_path.parts:
            continue
        paths.add(root.joinpath(*posix_path.parts))
    return sorted(paths, key=lambda path: os.fsencode(path.relative_to(root).as_posix()))


def scan_repo(root: pathlib.Path = ROOT, *, git_executable: str = "git") -> tuple[list[str], int]:
    errors = []
    scanned = 0

    try:
        paths = _git_release_paths(root, git_executable)
    except RuntimeError as exc:
        return [str(exc)], 0

    for path in paths:
        rel = path.relative_to(root).as_posix()
        try:
            metadata = os.lstat(path)
        except FileNotFoundError:
            # Deleted tracked paths are not part of the current source tree to scan.
            continue
        except OSError as exc:
            errors.append(f"Cannot stat release path: {rel}: {exc}")
            continue

        if stat.S_ISLNK(metadata.st_mode):
            errors.append(f"Unsafe symlink present: {rel}")
            continue
        if not stat.S_ISREG(metadata.st_mode):
            errors.append(f"Non-regular release path: {rel}")
            continue

        if path.name in FORBIDDEN_BASENAMES or path.suffix.lower() in FORBIDDEN_EXTENSIONS:
            errors.append(f"Forbidden file present: {rel}")
            continue

        suffix = path.suffix.lower()

        if metadata.st_size > MAX_SCAN_BYTES:
            errors.append(f"Oversized file (> {MAX_SCAN_BYTES} bytes): {rel}")
            continue

        try:
            with path.open("rb") as source:
                opened_metadata = os.fstat(source.fileno())
                if not stat.S_ISREG(opened_metadata.st_mode):
                    errors.append(f"Non-regular release path: {rel}")
                    continue
                if (opened_metadata.st_dev, opened_metadata.st_ino) != (metadata.st_dev, metadata.st_ino):
                    errors.append(f"Release path changed during scan: {rel}")
                    continue
                if opened_metadata.st_size > MAX_SCAN_BYTES:
                    errors.append(f"Oversized file (> {MAX_SCAN_BYTES} bytes): {rel}")
                    continue
                raw = source.read(MAX_SCAN_BYTES + 1)
        except OSError as exc:
            errors.append(f"Unreadable file: {rel}: {exc}")
            continue

        if len(raw) > MAX_SCAN_BYTES:
            errors.append(f"Oversized file (> {MAX_SCAN_BYTES} bytes): {rel}")
            continue

        scanned += 1

        if suffix in FONT_EXTENSIONS:
            if not is_valid_sfnt_font(raw):
                errors.append(f"Invalid sfnt font signature or directory: {rel}")
            content = raw.decode("latin-1")
            is_text = False
        elif suffix in RASTER_SIGNATURES:
            if not RASTER_SIGNATURES[suffix](raw):
                errors.append(f"Image extension does not match file signature: {rel}")
            content = raw.decode("latin-1")
            is_text = False
        else:
            try:
                content = raw.decode("utf-8")
            except UnicodeDecodeError:
                content = raw.decode("latin-1")
                is_text = False
            else:
                is_text = True

        # Paths in source/config are actionable; audit prose and data catalogs may record them as evidence.
        code_config_extensions = {".py", ".ps1", ".toml", ".json", ".yml", ".yaml", ".js", ".cjs", ".mjs", ".html", ".css", ".sql"}
        if is_text and suffix in code_config_extensions and not rel.startswith("docs/") and ABSOLUTE_PATH_PATTERN.search(content):
            errors.append(f"Hardcoded absolute machine path in code: {rel}")

        for label, pat in SECRET_PATTERNS:
            if pat.search(content):
                errors.append(f"{label} detected in: {rel}")

        # Check for hardcoded credential assignments
        if path.suffix in {".json", ".toml", ".yaml", ".yml"}:
            if re.search(
                r"""(?:api_key|access_token|secret_key)\s*[=:]\s*["'](?:sk-|ghp_|AKIA)[A-Za-z0-9_-]{12,}""",
                content,
                re.I,
            ):
                errors.append(f"Possible hardcoded credential assignment in: {rel}")

    return errors, scanned


def main(argv=None):
    parser = argparse.ArgumentParser(description="Scan public release files for secrets and unsafe artifacts.")
    parser.parse_args(argv)
    errors, count = scan_repo()
    if errors:
        print(f"SECURITY SCAN FAILED: {len(errors)} violations found:")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"SECURITY SCAN PASSED: {count} source files scanned, no credentials detected.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
