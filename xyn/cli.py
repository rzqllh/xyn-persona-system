"""Install, inspect, and remove prebuilt XYN adapter files."""
from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

from . import dispatch_gate
from .competencies import RESOURCE_DIR, TARGETS, CompetencyError, read_resource
from .gate import add_gate_parser
from .state import (
    BACKUP,
    MARKER,
    STATE,
    Change,
    InstallError,
    apply_changes,
    checked_path,
    digest,
    file_bytes,
    read_ledger,
    relative_parts,
    remove_empty,
    state_lock,
)


DEFAULT_DIST = Path(__file__).resolve().parents[1] / "dist"
POINTERS = {"AGENTS.md", "CLAUDE.md", "GEMINI.md"}
TEXT_MARKERS = (b"<!-- xyn-managed -->", b"# xyn-managed")
BLOCK_START = b"<!-- xyn-managed:start -->"
BLOCK_END = b"<!-- xyn-managed:end -->"
SKILL_DIRS = (".agents/skills", ".claude/skills", ".codex/skills")
STATUSES = ("ENFORCED", "ADVISORY", "UNSUPPORTED")
PROTECTED_USER_FILES = frozenset({
    "auth.json",
    "config.toml",
    "settings.json",
    ".env",
    ".env.local",
    "config.yaml",
    "oauth_creds.json",
    "google_accounts.json",
    "jetski-standalone-oauth-token",
    "credentials.json",
    ".credentials.json",
})


def _is_protected_user_file(name: str) -> bool:
    return PurePosixPath(name).name.lower() in PROTECTED_USER_FILES


def _example_sibling(name: str) -> str:
    p = PurePosixPath(name)
    example_name = f"{p.stem}.xyn-example{p.suffix}" if p.suffix else f"{p.name}.xyn-example"
    return str(p.with_name(example_name)) if p.parent != PurePosixPath(".") else example_name


def _destination(target: str, scope: str, name: str) -> str:
    first = name.split("/", 1)[0]
    if first == RESOURCE_DIR:
        return name
    if target == "codex" and scope != "user" and first == "skills":
        return f".agents/{name}"
    if target == "codex" and (scope == "user" or first in {"agents", "config.toml"}):
        return f".codex/{name}"
    if target == "antigravity-cli" and first in {"agents", "skills"}:
        return f".agents/{name}"
    if target == "antigravity-ide" and first in {"rules", "skills", "README.md"}:
        return f".agents/{name}"
    if target == "claude-code" and scope == "user" and first != ".claude":
        return f".claude/{name}"
    if target == "gemini-cli" and (scope == "user" or first == "skills"):
        return f".gemini/{name}"
    return name


def _hermes_root(dest: Path) -> Path:
    absolute = Path(os.path.abspath(dest.expanduser()))
    home = Path.home()
    live_locations = [(home, ".hermes"), (home / ".config", "hermes")]
    for key in ("LOCALAPPDATA", "APPDATA", "XDG_CONFIG_HOME"):
        if directory := os.environ.get(key):
            live_locations.append((Path(directory), "hermes"))
    lexical_live = {Path(os.path.abspath(parent / name)) for parent, name in live_locations}
    if lexical_live.intersection((absolute, *absolute.parents)):
        raise InstallError("Hermes --dest must be a separate sandbox, outside the live installation")
    resolved = absolute.resolve()
    resolved_live = {parent.resolve() / name for parent, name in live_locations}
    if resolved_live.intersection((resolved, *resolved.parents)):
        raise InstallError("Hermes --dest must be a separate sandbox, outside the live installation")
    return resolved


def _operation_root(args: argparse.Namespace) -> Path:
    if args.target == "hermes":
        if args.dest is None:
            raise InstallError("Hermes requires --dest with a separate sandbox directory")
        return _hermes_root(args.dest)
    if args.dest is not None:
        raise InstallError("--dest is only available for Hermes")
    base = Path.home() if args.scope == "user" else Path.cwd()
    return base.resolve()


def _payload(dist: Path, target: str, scope: str, root: Path) -> tuple[dict[str, bytes], str]:
    source = checked_path(dist.resolve(), target)
    if not source.is_dir():
        raise InstallError(f"Distribution target not found: {source}")
    if root == source or source in root.parents:
        raise InstallError("Install destination overlaps the prebuilt source")

    files = {}
    mapped_names = set()
    for item in sorted(source.rglob("*")):
        name = item.relative_to(source).as_posix()
        source_file = checked_path(source, name)
        if source_file.is_dir():
            continue
        content = file_bytes(source_file)
        if content is None:
            raise InstallError(f"Expected a prebuilt file: {source_file}")
        mapped = _destination(target, scope, name)
        relative_parts(mapped)
        normalized = os.path.normcase(mapped)
        if normalized in mapped_names:
            raise InstallError(f"Two prebuilt files map to {mapped}")
        mapped_names.add(normalized)
        files[mapped] = content

    capabilities = _destination(target, scope, "CAPABILITIES.md")
    if capabilities not in files:
        raise InstallError(f"Missing CAPABILITIES.md in {source}")
    _capability_counts(files[capabilities])
    return files, capabilities


def _is_pointer(name: str) -> bool:
    return name in POINTERS or (
        len(parts := name.split("/")) == 2
        and parts[0] in {".codex", ".claude", ".gemini"}
        and parts[1] in POINTERS
    )


def _append_block(original: bytes, content: bytes) -> bytes:
    if BLOCK_START in original or BLOCK_END in original:
        raise InstallError("The pointer already contains an untracked xyn-managed block")
    newline = b"\r\n" if b"\r\n" in original else b"\n"
    body = content.replace(b"\r\n", b"\n").rstrip(b"\n").replace(b"\n", newline)
    separator = newline * 2 if original else b""
    return original + separator + newline.join((BLOCK_START, body, BLOCK_END, b""))


def _obsolete_agy_wrapper(name: str, incoming: dict[str, bytes]) -> bool:
    parts = name.split("/")
    return (
        len(parts) == 4
        and parts[:2] == [".agents", "skills"]
        and parts[2].startswith("persona-")
        and parts[3] in {"SKILL.md", "RUNTIME.md", "runtime.json"}
        and f".agents/skills/xyn/references/{parts[2]}/PROCEDURE.md" in incoming
    )


def _plan_install(
    root: Path,
    ledger: dict,
    args: argparse.Namespace,
    payload: tuple[dict[str, bytes], str],
) -> tuple[list[Change], dict, list[str]]:
    incoming, capabilities = payload
    existing = ledger["targets"].get(args.target, {"files": {}})["files"]
    other_paths = {
        os.path.normcase(name)
        for target, entry in ledger["targets"].items() if target != args.target
        for name in entry["files"]
    }
    records = dict(existing)
    changes = []
    notices = []
    if args.target == "antigravity-cli" and ".agents/skills/xyn/SKILL.md" in incoming:
        for name, record in existing.items():
            if name in incoming or not _obsolete_agy_wrapper(name, incoming):
                continue
            path = checked_path(root, name)
            current = file_bytes(path)
            if current is not None:
                if digest(current) != record["sha256"]:
                    raise InstallError(f"Refusing to remove an edited legacy XYN skill file: {path}")
                changes.append(Change(name, current, None))
            del records[name]

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    for name, content in incoming.items():
        path = checked_path(root, name)
        current = file_bytes(path)
        record = existing.get(name)
        prefix = None
        backup = None
        if os.path.normcase(name) in other_paths:
            raise InstallError(f"File is owned by another installed target: {path}")

        if _is_protected_user_file(name) and current is not None:
            if record is None or digest(current) != record["sha256"]:
                records.pop(name, None)
                example_name = _example_sibling(name)
                if os.path.normcase(example_name) in other_paths:
                    raise InstallError(f"File is owned by another installed target: {checked_path(root, example_name)}")
                example_path = checked_path(root, example_name)
                example_current = file_bytes(example_path)
                records[example_name] = {"sha256": digest(content), "marker": MARKER}
                if example_current != content:
                    changes.append(Change(example_name, example_current, content))
                notices.append(f"Protected user file preserved: {name} -> wrote {example_name}")
                continue

        if record:
            prefix = record.get("pointer_prefix")
            if current is not None and digest(current) != record["sha256"]:
                if not args.force or prefix is not None:
                    raise InstallError(f"Refusing to overwrite an edited managed file: {path}")
                backup = f"{BACKUP}/{timestamp}/{name}"
            if prefix is not None:
                if current is None or prefix > len(current):
                    raise InstallError(f"Managed pointer is missing or invalid: {path}")
                content = _append_block(current[:prefix], content)
        elif current is not None and _is_pointer(name):
            prefix = len(current)
            content = _append_block(current, content)
        elif current is not None and not (current == content and content.startswith(TEXT_MARKERS)):
            if not args.force:
                raise InstallError(f"Refusing to overwrite an unmanaged file: {path} (use --force)")
            backup = f"{BACKUP}/{timestamp}/{name}"

        if backup and checked_path(root, backup, internal=True).exists():
            raise InstallError(f"Backup would overwrite an existing file: {backup}")
        new_record = {"sha256": digest(content), "marker": MARKER}
        if prefix is not None:
            new_record["pointer_prefix"] = prefix
        records[name] = new_record
        if current != content or backup:
            changes.append(Change(name, current, content, backup))
    return changes, {"files": records, "capabilities": capabilities}, notices


def install(args: argparse.Namespace) -> int:
    root = _operation_root(args)
    payload = _payload(args.dist, args.target, args.scope, root)
    ledger = read_ledger(root, TARGETS)
    changes, entry, notices = _plan_install(root, ledger, args, payload)
    if args.dry_run:
        print(f"Dry run: {args.target} -> {root} ({len(entry['files'])} files, {len(changes)} changes)")
        for notice in notices:
            print(f"  {notice}")
        for change in changes:
            details = " (remove legacy wrapper)" if change.after is None else ""
            if change.backup:
                details = f" (backup: {change.backup})"
            print(f"  {change.name}{details}")
        return 0
    if not changes and entry == ledger["targets"].get(args.target):
        for notice in notices:
            print(notice)
        print(f"Already installed {args.target} in {root}")
        return 0

    created_root = False
    if not root.exists():
        root.mkdir()
        created_root = True

    try:
        with state_lock(root) as created_state:
            ledger = read_ledger(root, TARGETS)
            changes, entry, notices = _plan_install(root, ledger, args, payload)
            if not changes and entry == ledger["targets"].get(args.target):
                for notice in notices:
                    print(notice)
                print(f"Already installed {args.target} in {root}")
                return 0
            ledger["targets"][args.target] = entry
            ledger["owns_state_directory"] |= created_state
            apply_changes(root, ledger, changes, prune=any(change.after is None for change in changes))
    except (OSError, InstallError):
        if created_root:
            remove_empty(root)
        raise
    for notice in notices:
        print(notice)
    for change in changes:
        if change.backup:
            print(f"Backup: {root / change.backup}")
    print(f"Installed {args.target} in {root} ({len(entry['files'])} files)")
    return 0


def uninstall(args: argparse.Namespace) -> int:
    root = _operation_root(args)
    if not root.exists():
        print(f"Nothing installed for {args.target} in {root}")
        return 0

    remove_state = False
    with state_lock(root):
        ledger = read_ledger(root, TARGETS)
        entry = ledger["targets"].get(args.target)
        if entry is None:
            print(f"Nothing installed for {args.target} in {root}")
            return 0

        changes = []
        retained = {}
        for name, record in entry["files"].items():
            try:
                current = file_bytes(checked_path(root, name))
            except InstallError:
                print(f"Retained edited file: {root / name}")
                retained[name] = record
                continue
            if current is None:
                continue
            if digest(current) != record["sha256"]:
                label = "Preserved protected user file" if _is_protected_user_file(name) else "Retained edited file"
                print(f"{label}: {root / name}")
                retained[name] = record
                continue
            prefix = record.get("pointer_prefix")
            changes.append(Change(name, current, current[:prefix] if prefix is not None else None))

        if retained:
            entry["files"] = retained
        else:
            del ledger["targets"][args.target]
            remove_state = not ledger["targets"] and ledger["owns_state_directory"]
        apply_changes(root, ledger, changes, prune=True)

    if remove_state:
        remove_empty(checked_path(root, STATE, internal=True))
    print(f"Uninstalled {args.target} from {root} ({len(changes)} files removed or restored)")
    return 0


def _capability_counts(data: bytes) -> dict[str, int]:
    counts = dict.fromkeys(STATUSES, 0)
    for line in data.decode("utf-8").splitlines():
        if not line.startswith("| `XYN-"):
            continue
        cells = line.strip().strip("|").split("|")[1:6]
        if len(cells) != 5:
            raise InstallError("Malformed CAPABILITIES.md row")
        for cell in cells:
            status = cell.strip().split(" ", 1)[0]
            if status not in counts:
                raise InstallError(f"Unknown CAPABILITIES.md status: {status}")
            counts[status] += 1
    if not sum(counts.values()):
        raise InstallError("CAPABILITIES.md has no capability rows")
    return counts


def _report_target(scope: str, root: Path, target: str, entry: dict) -> bool:
    valid = True
    capabilities = None
    for name, record in entry["files"].items():
        try:
            data = file_bytes(checked_path(root, name))
            if data is None:
                raise InstallError("missing file")
            if digest(data) != record["sha256"]:
                raise InstallError("hash mismatch")
            if name == entry["capabilities"]:
                capabilities = data
        except (OSError, InstallError) as error:
            print(f"  {name}: {error}")
            valid = False
    if capabilities is not None:
        try:
            counts = _capability_counts(capabilities)
            statuses = " ".join(f"{status}={counts[status]}" for status in STATUSES)
            print(f"{scope} {target}: {statuses}")
        except (UnicodeError, InstallError) as error:
            print(f"  {entry['capabilities']}: {error}")
            valid = False
    print(f"{scope} {target}: integrity {'OK' if valid else 'ERROR'}")
    return valid


def _report_skills(scope: str, root: Path, ledger: dict) -> None:
    managed = {os.path.normcase(name) for entry in ledger["targets"].values() for name in entry["files"]}
    found = False
    for name in SKILL_DIRS:
        directory = root / name
        try:
            for skill in sorted(directory.iterdir()):
                skill_file = skill / "SKILL.md"
                if os.path.normcase(skill_file.relative_to(root).as_posix()) in managed:
                    continue
                if skill_file.is_file():
                    print(f"{scope} host skills (informational): {skill.name} [{name}]")
                    found = True
        except FileNotFoundError:
            continue
        except OSError as error:
            print(f"{scope} host skills (informational): unable to inspect {name}: {error}")
    if not found:
        print(f"{scope} host skills (informational): none found")


def doctor(args: argparse.Namespace) -> int:
    if args.dest is not None:
        if args.scope is not None:
            raise InstallError("doctor accepts either --scope or --dest")
        roots = [("dest", _hermes_root(args.dest))]
    else:
        roots = []
        if args.scope in (None, "project"):
            roots.append(("project", Path.cwd().resolve()))
        if args.scope in (None, "user"):
            roots.append(("user", Path.home().resolve()))

    valid = True
    for scope, root in roots:
        try:
            ledger = read_ledger(root, TARGETS)
        except (OSError, InstallError) as error:
            print(f"{scope}: integrity ERROR ({error})")
            valid = False
            ledger = {"targets": {}}
        if not ledger["targets"]:
            print(f"{scope}: no XYN targets installed")
        for target, entry in ledger["targets"].items():
            valid = _report_target(scope, root, target, entry) and valid
        if scope != "dest":
            _report_skills(scope, root, ledger)
    print("Native XYN competencies use bundled local resources.")
    return 0 if valid else 1


def list_targets(_args: argparse.Namespace) -> int:
    for target in TARGETS:
        print(target)
    return 0


def competency(args: argparse.Namespace) -> int:
    """Print a local persona competency or one of its repository resources."""
    default_root = args.dist / args.target if args.target else DEFAULT_DIST.parent
    root = args.root or default_root
    print(read_resource(root, args.persona_id, args.resource, target=args.target), end="")
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="xyn", description="Manage prebuilt XYN persona adapters and apply governance gates.")
    parser.add_argument("--dist", type=Path, default=DEFAULT_DIST, help="prebuilt targets directory")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, action in (
        ("install", install), ("doctor", doctor), ("uninstall", uninstall), ("list", list_targets)
    ):
        command = commands.add_parser(name)
        command.set_defaults(action=action)
        command.add_argument("--dist", type=Path, default=argparse.SUPPRESS, help="prebuilt targets directory")
        if name in ("install", "uninstall"):
            command.add_argument("--target", choices=TARGETS, required=True)
            command.add_argument("--scope", choices=("project", "user"), default="project")
        elif name == "doctor":
            command.add_argument("--scope", choices=("project", "user"))
        if name != "list":
            command.add_argument("--dest", type=Path, help="explicit Hermes sandbox directory")
        if name == "install":
            command.add_argument("--dry-run", action="store_true")
            command.add_argument("--force", action="store_true")
    add_gate_parser(commands)
    dispatch_gate.add_parser(commands)
    competency_command = commands.add_parser("competency", help="read a locally bundled persona competency")
    competency_command.add_argument("persona_id", help="canonical ID, for example XYN-04")
    competency_command.add_argument("resource", nargs="?", default="SKILL.md", help="relative resource path")
    competency_command.add_argument("--target", choices=TARGETS, help="read from a prebuilt or installed target bundle")
    competency_command.add_argument("--root", type=Path, help="explicit XYN repository or distribution root")
    competency_command.set_defaults(action=competency)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        return args.action(args)
    except (InstallError, CompetencyError, OSError, UnicodeError, RuntimeError) as error:
        print(f"xyn: {error}", file=sys.stderr)
        return 1
