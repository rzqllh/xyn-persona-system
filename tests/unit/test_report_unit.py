"""Unit tests for run report generation and evidence storage."""
from __future__ import annotations

import json
from pathlib import Path
from core.evidence.report import (
    create_run_report,
    generate_evidence_id,
    save_run_report,
)


def test_generate_evidence_id():
    payload = {"task": "test", "status": "COMPLETED"}
    ev_id = generate_evidence_id(payload)
    assert ev_id.startswith("EVID-")
    assert len(ev_id.split("-")) >= 3


def test_create_run_report():
    report = create_run_report(
        run_id="run-12345",
        task="Audit system",
        controller="01_xyn_ritsuka-orchestrator",
        execution_mode="STANDARD",
        routing={"specialists": [{"role": "14_xyn_reika-auditor"}]},
        specialist_runs=[{"role": "14_xyn_reika-auditor", "output": "ok"}],
        qa_runs=[{"reviewer": "13_xyn_rinne-tester", "verdict": "PASS"}],
        synthesis="All verified.",
        status="COMPLETED",
        error=None,
    )
    assert report["run_id"] == "run-12345"
    assert report["task"] == "Audit system"
    assert report["status"] == "COMPLETED"
    assert report["evidence_id"].startswith("EVID-")


def test_save_run_report(tmp_path: Path):
    report = create_run_report(
        run_id="abc-999",
        task="Test save",
        controller="01_xyn_ritsuka-orchestrator",
        execution_mode="STANDARD",
        routing={},
        specialist_runs=[],
        qa_runs=[],
        synthesis="Saved.",
        status="SUCCESS",
    )
    saved_file = save_run_report(report, runs_dir=tmp_path)
    assert saved_file.exists()
    assert saved_file.name == "xyn-abc-999.json"
    
    loaded = json.loads(saved_file.read_text(encoding="utf-8"))
    assert loaded["run_id"] == "abc-999"
    assert loaded["status"] == "SUCCESS"


def test_save_run_report_permission_denied_fallback(monkeypatch, tmp_path: Path):
    """Verify fallback to safe alternate location when primary directory raises PermissionError."""
    from unittest.mock import MagicMock

    report = create_run_report(
        run_id="perm-fail-001",
        task="Test permission fallback",
        controller="01_xyn_ritsuka-orchestrator",
        execution_mode="STANDARD",
        routing={},
        specialist_runs=[],
        qa_runs=[],
        synthesis="Saved.",
        status="SUCCESS",
    )

    unwritable_dir = tmp_path / "read_only_dir"
    unwritable_dir.mkdir(parents=True, exist_ok=True)

    # Monkeypatch write_text on unwritable_dir to raise PermissionError
    orig_write_text = Path.write_text

    def mock_write_text(self, *args, **kwargs):
        if "read_only_dir" in str(self):
            raise PermissionError("[Errno 13] Permission denied simulated")
        return orig_write_text(self, *args, **kwargs)

    monkeypatch.setattr(Path, "write_text", mock_write_text)

    saved_file = save_run_report(report, runs_dir=unwritable_dir)
    assert saved_file.exists()
    assert saved_file.name == "xyn-perm-fail-001.json"
    assert "read_only_dir" not in str(saved_file)
    assert saved_file.parent.exists()


def test_create_run_report_redacts_confidential_secrets():
    """Verify secrets and confidential credentials are redacted before evidence hashing."""
    report = create_run_report(
        run_id="sec-leak-001",
        task="Connect using AIzaSyA1B2C3D4E5F6G7H8I9J0K1L2M3N4O5P6Q and secret: my_secret_pass",
        controller="01_xyn_ritsuka-orchestrator",
        execution_mode="STANDARD",
        routing={"token": "Bearer test_bearer_token_xyz_123"},
        specialist_runs=[{"output": "Found ghp_" + "1234567890abcdef1234567890abcdef1234 in repo"}],
        qa_runs=[{"reviewer": "13_xyn_rinne-tester", "verdict": "PASS"}],
        synthesis="Deployment completed with kata sandi: supersecret",
        status="SUCCESS",
        error="Failed on sk-" + "1234567890abcdef12345678",
    )

    # Verify no raw secrets survive
    raw_json = json.dumps(report)
    assert "AIzaSy" not in raw_json
    assert "my_secret_pass" not in raw_json
    assert "test_bearer_token_xyz" not in raw_json
    assert "ghp_12345" not in raw_json
    assert "supersecret" not in raw_json
    assert "sk-1234" not in raw_json

    # Verify redaction markers
    assert "[REDACTED_CONFIDENTIAL]" in report["task"]
    assert "[REDACTED_CONFIDENTIAL]" in report["synthesis"]
    assert "[REDACTED_CONFIDENTIAL]" in report["error"]


def test_save_run_report_exhaustion_raises_evidence_persistence_error(monkeypatch, tmp_path: Path):
    """Verify that when all approved durable destinations fail, EvidencePersistenceError is raised."""
    from core.evidence.report import EvidencePersistenceError

    report = create_run_report(
        run_id="exhaust-001",
        task="Test fallback exhaustion",
        controller="01_xyn_ritsuka-orchestrator",
        execution_mode="STANDARD",
        routing={},
        specialist_runs=[],
        qa_runs=[],
        synthesis="Saved.",
        status="SUCCESS",
    )

    def always_fail_write(self, *args, **kwargs):
        raise OSError("Disk I/O failure simulated")

    monkeypatch.setattr(Path, "write_text", always_fail_write)

    import pytest
    with pytest.raises(EvidencePersistenceError, match="Refusing to silently use temporary directory"):
        save_run_report(report, runs_dir=tmp_path, allow_ephemeral_fallback=False)


def test_save_run_report_ephemeral_fallback_explicitly_marked(monkeypatch, tmp_path: Path):
    """Verify that ephemeral fallback is explicitly marked as non-durable and degraded."""
    orig_write_text = Path.write_text

    def fail_durable_write(self, *args, **kwargs):
        if "xyn_runs" not in str(self):
            raise PermissionError("Durable storage locked")
        return orig_write_text(self, *args, **kwargs)

    monkeypatch.setattr(Path, "write_text", fail_durable_write)

    report = create_run_report(
        run_id="ephem-001",
        task="Test ephemeral fallback",
        controller="01_xyn_ritsuka-orchestrator",
        execution_mode="STANDARD",
        routing={},
        specialist_runs=[],
        qa_runs=[],
        synthesis="Saved.",
        status="SUCCESS",
    )

    saved_file = save_run_report(report, runs_dir=tmp_path, allow_ephemeral_fallback=True)
    assert saved_file.exists()
    assert "xyn_runs" in str(saved_file)

    loaded = json.loads(saved_file.read_text(encoding="utf-8"))
    assert loaded["is_durable"] is False
    assert loaded["durability_warning"] == "DEGRADED_EPHEMERAL_TEMP_STORAGE"


def test_load_run_report_recovery(tmp_path: Path):
    """Verify evidence recovery via path, run_id, and evidence_id."""
    from core.evidence.report import load_run_report

    report = create_run_report(
        run_id="rec-test-777",
        task="Test recovery mechanism",
        controller="01_xyn_ritsuka-orchestrator",
        execution_mode="STANDARD",
        routing={},
        specialist_runs=[],
        qa_runs=[],
        synthesis="Recovery verified.",
        status="SUCCESS",
    )
    saved_file = save_run_report(report, runs_dir=tmp_path)
    ev_id = report["evidence_id"]

    # 1. Load by file path
    loaded1 = load_run_report(saved_file)
    assert loaded1["run_id"] == "rec-test-777"

    # 2. Load by run_id
    loaded2 = load_run_report("rec-test-777", search_dirs=[tmp_path])
    assert loaded2["evidence_id"] == ev_id

    # 3. Load by evidence_id
    loaded3 = load_run_report(ev_id, search_dirs=[tmp_path])
    assert loaded3["run_id"] == "rec-test-777"

    # 4. Unknown ID raises FileNotFoundError
    import pytest
    with pytest.raises(FileNotFoundError, match="could not be recovered"):
        load_run_report("non-existent-id", search_dirs=[tmp_path])
