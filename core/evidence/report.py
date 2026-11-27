"""Run Report Generation and Evidence Ledger.

Manages persistent run reports, verifiable evidence IDs (EVID-*),
audit trails, confidential data redaction, and durable storage fallbacks.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import logging
import os
import pathlib
import re
import tempfile
import uuid
from typing import Any, Dict, List, Optional

logger = logging.getLogger("xyn.evidence")


class EvidencePersistenceError(Exception):
    """Raised when evidence cannot be persisted to an approved durable storage location."""
    pass


# Redaction patterns for secrets in evidence reports
REDACT_PATTERNS = [
    re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b"),              # Google API Key
    re.compile(r"\bsk-[a-zA-Z0-9]{20,}\b"),                 # OpenAI API Key
    re.compile(r"\bsk-ant-[a-zA-Z0-9\-_]{20,}\b"),          # Anthropic API Key
    re.compile(r"\bghp_[a-zA-Z0-9]{36}\b"),                 # GitHub Token
    re.compile(r"\bBearer\s+[a-zA-Z0-9\._\-]+\b", re.I),    # Bearer token
    re.compile(r"-----BEGIN\s+[A-Z\s]+PRIVATE\s+KEY-----[\s\S]*?-----END\s+[A-Z\s]+PRIVATE\s+KEY-----"),
    re.compile(r"\b(?:api[_-]?key|secret|password|passwd|token)\s*[:=]\s*['\"]?[^\s'\"]+['\"]?", re.I),
    re.compile(r"\b(?:kata\s*sandi|kode\s*otp)\s*[:=]\s*['\"]?[^\s'\"]+['\"]?", re.I),
]


def redact_confidential(val: Any) -> Any:
    """Recursively scrub secrets and confidential credentials from report structures."""
    if isinstance(val, str):
        sanitized = val
        for pat in REDACT_PATTERNS:
            sanitized = pat.sub("[REDACTED_CONFIDENTIAL]", sanitized)
        return sanitized
    elif isinstance(val, dict):
        return {k: redact_confidential(v) for k, v in val.items()}
    elif isinstance(val, list):
        return [redact_confidential(item) for item in val]
    return val


def generate_evidence_id(payload: Any) -> str:
    """Generate a deterministic evidence ID with timestamp and sha256 prefix."""
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    h = hashlib.sha256(raw).hexdigest()[:8]
    return f"EVID-{ts}-{h}"


def get_default_runs_dir() -> pathlib.Path:
    """Return the default durable storage path for run reports, falling back cleanly."""
    # 1. Prefer local workspace .runs directory
    repo_root = pathlib.Path(__file__).resolve().parents[2]
    workspace_runs = repo_root / ".runs"
    try:
        workspace_runs.mkdir(parents=True, exist_ok=True)
        test_file = workspace_runs / ".write_test"
        test_file.touch()
        test_file.unlink(missing_ok=True)
        return workspace_runs
    except OSError:
        pass

    # 2. Try LOCALAPPDATA
    base = os.environ.get("LOCALAPPDATA")
    if base:
        p = pathlib.Path(base) / "XynPersonaRuns"
        try:
            p.mkdir(parents=True, exist_ok=True)
            test_file = p / ".write_test"
            test_file.touch()
            test_file.unlink(missing_ok=True)
            return p
        except OSError:
            pass

    # Fallback to local workspace if possible
    return workspace_runs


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
    """Create a structured, traceable run report dictionary with confidential data redacted."""
    rid = run_id or uuid.uuid4().hex[:16]
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    
    raw_report: Dict[str, Any] = {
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
    report = redact_confidential(raw_report)
    report["evidence_id"] = generate_evidence_id(report)
    return report


def save_run_report(
    report: Dict[str, Any],
    runs_dir: Optional[pathlib.Path] = None,
    *,
    allow_ephemeral_fallback: bool = False,
) -> pathlib.Path:
    """Save a run report to disk as JSON with robust fallback to durable storage.

    If primary target fails, falls back to workspace .runs or LOCALAPPDATA.
    Temporary directories must NOT silently become the authoritative permanent evidence store.
    If every durable destination fails, raises EvidencePersistenceError unless
    allow_ephemeral_fallback is explicitly set to True.
    """
    rid = report.get("run_id", uuid.uuid4().hex[:16])
    serialized = json.dumps(report, indent=2, ensure_ascii=False)

    # 1. Try provided runs_dir if given
    if runs_dir is not None:
        try:
            runs_dir.mkdir(parents=True, exist_ok=True)
            file_path = runs_dir / f"xyn-{rid}.json"
            file_path.write_text(serialized, encoding="utf-8")
            report["is_durable"] = True
            return file_path
        except (OSError, PermissionError) as exc:
            logger.warning(f"Target runs_dir '{runs_dir}' failed write: {exc}")

    # 2. Try durable workspace .runs
    repo_root = pathlib.Path(__file__).resolve().parents[2]
    durable_ws = repo_root / ".runs"
    if durable_ws != runs_dir:
        try:
            durable_ws.mkdir(parents=True, exist_ok=True)
            file_path = durable_ws / f"xyn-{rid}.json"
            file_path.write_text(serialized, encoding="utf-8")
            report["is_durable"] = True
            return file_path
        except (OSError, PermissionError) as exc:
            logger.warning(f"Durable workspace .runs failed write: {exc}")

    # 3. Try durable LOCALAPPDATA
    base = os.environ.get("LOCALAPPDATA")
    if base:
        durable_appdata = pathlib.Path(base) / "XynPersonaRuns"
        if durable_appdata != runs_dir:
            try:
                durable_appdata.mkdir(parents=True, exist_ok=True)
                file_path = durable_appdata / f"xyn-{rid}.json"
                file_path.write_text(serialized, encoding="utf-8")
                report["is_durable"] = True
                return file_path
            except (OSError, PermissionError) as exc:
                logger.warning(f"Durable LOCALAPPDATA runs dir failed write: {exc}")

    # 4. Durable destinations exhausted
    if not allow_ephemeral_fallback:
        raise EvidencePersistenceError(
            f"Failed to persist evidence report '{rid}' to any approved durable storage location. "
            f"Both workspace .runs and LOCALAPPDATA are unavailable. "
            f"Refusing to silently use temporary directory as authoritative storage."
        )

    # 5. Degraded ephemeral fallback when explicitly authorized
    tmp_dir = pathlib.Path(tempfile.gettempdir()) / "xyn_runs"
    try:
        tmp_dir.mkdir(parents=True, exist_ok=True)
        file_path = tmp_dir / f"xyn-{rid}.json"
        report["is_durable"] = False
        report["durability_warning"] = "DEGRADED_EPHEMERAL_TEMP_STORAGE"
        file_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        logger.warning(f"Evidence report '{rid}' written to DEGRADED ephemeral storage: {file_path}")
        return file_path
    except (OSError, PermissionError) as exc:
        raise EvidencePersistenceError(
            f"Emergency ephemeral fallback also failed for report '{rid}': {exc}"
        ) from exc


def load_run_report(
    identifier: str | pathlib.Path,
    search_dirs: Optional[List[pathlib.Path]] = None,
) -> Dict[str, Any]:
    """Recover and validate a persisted run report by path, run_id, or evidence_id."""
    p = pathlib.Path(identifier)
    if p.is_file():
        return json.loads(p.read_text(encoding="utf-8"))

    repo_root = pathlib.Path(__file__).resolve().parents[2]
    dirs = search_dirs or [
        repo_root / ".runs",
        pathlib.Path(os.environ.get("LOCALAPPDATA", "")) / "XynPersonaRuns",
        pathlib.Path(tempfile.gettempdir()) / "xyn_runs",
    ]

    id_str = str(identifier).strip()
    for d in dirs:
        if not d.exists():
            continue
        direct = d / f"xyn-{id_str}.json"
        if direct.is_file():
            return json.loads(direct.read_text(encoding="utf-8"))
        for f in d.glob("xyn-*.json"):
            try:
                content = json.loads(f.read_text(encoding="utf-8"))
                if content.get("run_id") == id_str or content.get("evidence_id") == id_str:
                    return content
            except Exception:
                continue

    raise FileNotFoundError(
        f"Run report '{identifier}' could not be recovered from any configured search location."
    )
