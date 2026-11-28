"""Read only the workspace evidence needed by the XYN review and status commands."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from ..evidence.report import redact_confidential
from ..routing.roster import ID_TO_HANDLE, normalize_profile_id


def current_diff(workspace: Path) -> str:
    """Return the tracked staged and unstaged diff while excluding protected paths."""
    command = [
        "git", "diff", "--no-ext-diff", "--no-textconv", "--no-color", "HEAD", "--", ".",
        ":(exclude,glob,icase)**/.env*", ":(exclude,glob,icase)**/config.yaml",
        ":(exclude,glob,icase)**/*credential*", ":(exclude,glob,icase)**/*secret*",
    ]
    result = subprocess.run(
        command, cwd=workspace, capture_output=True, encoding="utf-8", errors="replace",
        check=True, timeout=15,
    )
    return redact_confidential(result.stdout)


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
