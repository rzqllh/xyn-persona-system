"""Read only the workspace evidence needed by the XYN review and status commands."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
from pathlib import Path

from ..evidence.report import redact_confidential
from ..routing.roster import ID_TO_HANDLE, normalize_profile_id


PROTECTED_PATHS = (
    ":(exclude,glob,icase)**/.env*", ":(exclude,glob,icase)**/config.yaml",
    ":(exclude,glob,icase)**/*credential*", ":(exclude,glob,icase)**/*secret*",
    ":(exclude,glob,icase)**/.runs/**", ":(exclude,glob,icase)**/.xyn/**",
)


def _git(workspace: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", *args, "--", ".", *PROTECTED_PATHS], cwd=workspace,
        capture_output=True, check=True, timeout=15,
    ).stdout


def current_diff(workspace: Path) -> str:
    """Return the tracked staged and unstaged diff while excluding protected paths."""
    result = _git(workspace, "diff", "--no-ext-diff", "--no-textconv", "--no-color", "HEAD")
    return redact_confidential(result.decode("utf-8", errors="replace"))


def artifact_fingerprint(workspace: Path, *, tracked_only: bool = False) -> str:
    """Track exact changes within the workspace scope reviewed by the checker."""
    digest = hashlib.sha256()
    digest.update(subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=workspace, capture_output=True, check=True, timeout=15,
    ).stdout)
    digest.update(_git(workspace, "diff", "--binary", "--no-ext-diff", "--no-textconv", "--no-color", "HEAD"))
    digest.update(_git(workspace, "diff", "--cached", "--raw", "HEAD"))
    if not tracked_only:
        root = workspace.resolve()
        paths = _git(workspace, "ls-files", "-z", "--others", "--exclude-standard")
        for name in sorted(filter(None, paths.split(b"\0"))):
            path = root / os.fsdecode(name)
            if not path.parent.resolve().is_relative_to(root):
                raise OSError(f"Workspace path escapes the reviewed scope: {path.name}")
            digest.update(name + b"\0")
            if path.is_symlink():
                digest.update(os.fsencode(os.readlink(path)))
            elif path.is_file():
                if not path.resolve().is_relative_to(root):
                    raise OSError(f"Workspace path escapes the reviewed scope: {path.name}")
                with path.open("rb") as stream:
                    for chunk in iter(lambda: stream.read(65536), b""):
                        digest.update(chunk)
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
