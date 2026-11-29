"""Read only the workspace evidence needed by the XYN review and status commands."""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import subprocess
from pathlib import Path

from ..evidence.report import redact_confidential
from ..routing.roster import ID_TO_HANDLE, normalize_profile_id


PROTECTED_PATHS = (
    ":(exclude,glob,icase)**/.env*", ":(exclude,glob,icase)**/config.yaml",
    ":(exclude,glob,icase)**/*credential*", ":(exclude,glob,icase)**/*secret*",
    ":(exclude,glob,icase)**/.env*/**", ":(exclude,glob,icase)**/*credential*/**",
    ":(exclude,glob,icase)**/*secret*/**", ":(exclude,glob,icase)**/.runs/**",
    ":(exclude,glob,icase)**/.xyn/**",
)


def _git(workspace: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", *args, "--", ".", *PROTECTED_PATHS], cwd=workspace,
        capture_output=True, check=True, timeout=15,
    ).stdout


MAX_REVIEW_BYTES = 64 * 1024
MAX_UNTRACKED_FILE_BYTES = 16 * 1024
MAX_UNTRACKED_FILES = 32
BINARY_DIFF_HEADER = re.compile(rb"(?m)^(?:Binary files .* differ|GIT binary patch)\r?$")
NON_TEXT_BYTES = re.compile(rb"[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f]")


class ReviewEvidenceError(OSError):
    """The selected workspace evidence cannot safely be presented for review."""


def _review_text(data: bytes, description: str) -> str:
    if NON_TEXT_BYTES.search(data):
        raise ReviewEvidenceError(f"{description} contains binary data.")
    try:
        return redact_confidential(data.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ReviewEvidenceError(f"{description} is not UTF-8 text.") from exc


def current_diff(workspace: Path) -> str:
    """Return the complete tracked staged and unstaged diff, excluding protected paths."""
    args = ("--no-ext-diff", "--no-textconv", "--no-color")
    staged = _git(workspace, "diff", "--cached", *args, "HEAD")
    unstaged = _git(workspace, "diff", *args)
    if BINARY_DIFF_HEADER.search(staged) or BINARY_DIFF_HEADER.search(unstaged):
        raise ReviewEvidenceError("Tracked workspace diff contains a binary change.")
    result = unstaged
    if staged:
        result = b"Staged changes (HEAD to index):\n" + staged
        if unstaged:
            result += b"\nUnstaged changes (index to workspace):\n" + unstaged
    if len(result) > MAX_REVIEW_BYTES:
        raise ReviewEvidenceError("Tracked workspace diff exceeds the review byte limit.")
    return _review_text(result, "Tracked workspace diff")


def _untracked_paths(workspace: Path) -> list[bytes]:
    paths = _git(workspace, "ls-files", "-z", "--others", "--exclude-standard")
    names = sorted(filter(None, paths.split(b"\0")))
    if len(names) > MAX_UNTRACKED_FILES:
        raise ReviewEvidenceError("Untracked artifacts exceed the review file limit.")
    return names


def _regular_workspace_file(root: Path, name: bytes) -> Path:
    relative = Path(os.fsdecode(name))
    if not relative.parts or relative.anchor or ".." in relative.parts:
        raise ReviewEvidenceError("An untracked path escapes the reviewed workspace.")
    path = root
    for part in relative.parts:
        path = path / part
        entry = path.lstat()
        if stat.S_ISLNK(entry.st_mode) or (
            getattr(entry, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ):
            raise ReviewEvidenceError("An untracked artifact uses a symlink or reparse point.")
    if not stat.S_ISREG(entry.st_mode):
        raise ReviewEvidenceError("An untracked artifact is not a regular file.")
    return path


def _read_untracked_file(root: Path, name: bytes) -> bytes:
    try:
        path = _regular_workspace_file(root, name)
        with path.open("rb") as stream:
            data = stream.read(MAX_UNTRACKED_FILE_BYTES + 1)
    except ReviewEvidenceError:
        raise
    except OSError as exc:
        raise ReviewEvidenceError("An untracked artifact could not be safely read.") from exc
    if len(data) > MAX_UNTRACKED_FILE_BYTES:
        raise ReviewEvidenceError("An untracked artifact exceeds the per-file review byte limit.")
    return data


def untracked_text_evidence(workspace: Path, *, byte_budget: int) -> list[dict[str, str]]:
    """Read bounded UTF-8 evidence for Git-visible, unprotected untracked files."""
    root = workspace.resolve()
    evidence = []
    for name in _untracked_paths(workspace):
        data = _read_untracked_file(root, name)
        rendered = {
            "path": redact_confidential(os.fsdecode(name)),
            "content": _review_text(data, "An untracked artifact"),
        }
        # Include JSON framing, escaping, and redaction expansions in the prompt budget.
        byte_budget -= len(json.dumps(rendered, ensure_ascii=True).encode("ascii")) + 2
        if byte_budget < 0:
            raise ReviewEvidenceError("Untracked artifacts exceed the combined review byte limit.")
        evidence.append(rendered)
    return evidence


def artifact_fingerprint(workspace: Path, *, tracked_only: bool = False) -> str:
    """Track exact changes within the workspace scope reviewed by the checker."""
    digest = hashlib.sha256()
    digest.update(subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=workspace, capture_output=True, check=True, timeout=15,
    ).stdout)
    digest.update(_git(workspace, "diff", "--binary", "--no-ext-diff", "--no-textconv", "--no-color", "HEAD"))
    digest.update(_git(workspace, "diff", "--cached", "--raw", "--no-abbrev", "HEAD"))
    if not tracked_only:
        root = workspace.resolve()
        for name in _untracked_paths(workspace):
            digest.update(name + b"\0")
            digest.update(_read_untracked_file(root, name))
            digest.update(b"\0")
    return digest.hexdigest()


def read_runs(runs_dir: Path) -> list[dict]:
    """Expose identifiers and gate outcomes from recorded runs, without replaying prompts."""
    runs = []
    for path in runs_dir.glob("xyn-*.json"):
        try:
            report = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(report, dict) or not isinstance(report.get("run_id"), str):
                continue
            specialists = report.get("specialist_runs", [])
            checks = report.get("qa_runs", [])
            if not isinstance(specialists, list) or not isinstance(checks, list):
                continue
        except (OSError, UnicodeError, ValueError):
            continue
        runs.append({
            "run_id": report["run_id"],
            "timestamp": str(report.get("timestamp", "")),
            "evidence_id": report.get("evidence_id"),
            "status": report.get("status", "UNKNOWN"),
            "error": report.get("error"),
            "specialists": [
                ID_TO_HANDLE.get(normalize_profile_id(item.get("profile")))
                for item in specialists if isinstance(item, dict)
            ],
            "assistants": [
                {
                    "profile": ID_TO_HANDLE.get(normalize_profile_id(item["assistant"].get("profile"))),
                    "status": item["assistant"].get("status"),
                }
                for item in specialists if isinstance(item, dict) and isinstance(item.get("assistant"), dict)
            ],
            "gates": [
                {
                    "checker": ID_TO_HANDLE.get(normalize_profile_id(item.get("reviewer"))),
                    "verdict": item.get("final_verdict"),
                    "open": not item.get("is_approved", False),
                }
                for item in checks if isinstance(item, dict)
            ],
        })
    return sorted(runs, key=lambda report: (report["timestamp"], report["run_id"]), reverse=True)
