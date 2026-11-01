"""Run Report Generation and Evidence Ledger.

Manages persistent run reports, verifiable evidence IDs (EVID-*),
audit trails, and offline diagnostics.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import pathlib
import uuid
from typing import Any, Dict, List, Optional


def generate_evidence_id(payload: Any) -> str:
    """Generate a deterministic evidence ID with timestamp and sha256 prefix."""
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    h = hashlib.sha256(raw).hexdigest()[:8]
    return f"EVID-{ts}-{h}"


def get_default_runs_dir() -> pathlib.Path:
    """Return the default storage path for run reports."""
    base = os.environ.get("LOCALAPPDATA")
    if base:
        p = pathlib.Path(base) / "XynPersonaRuns"
    else:
        p = pathlib.Path.home() / ".xyn" / "runs"
    p.mkdir(parents=True, exist_ok=True)
    return p


def create_run_report(
    *,
    run_id: Optional[str] = None,
    task: str,
    controller: str,
    execution_mode: str,
    routing: Dict[str, Any],
    specialist_runs: List[Dict[str, Any]],
    qa_runs: List[Dict[str, Any]],
    synthesis: str,
    status: str,
    error: Optional[str] = None,
) -> Dict[str, Any]:
    """Create a structured, traceable run report dictionary."""
    rid = run_id or uuid.uuid4().hex[:16]
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    
    report: Dict[str, Any] = {
        "run_id": rid,
        "timestamp": now,
        "task": task,
        "controller": controller,
        "execution_mode": execution_mode,
        "routing": routing,
        "specialist_runs": specialist_runs,
        "qa_runs": qa_runs,
        "synthesis": synthesis,
        "status": status,
        "error": error,
    }
    report["evidence_id"] = generate_evidence_id(report)
    return report


def save_run_report(report: Dict[str, Any], runs_dir: Optional[pathlib.Path] = None) -> pathlib.Path:
    """Save a run report to disk as JSON."""
    target_dir = runs_dir or get_default_runs_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    rid = report.get("run_id", uuid.uuid4().hex[:16])
    file_path = target_dir / f"xyn-{rid}.json"
    file_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return file_path
