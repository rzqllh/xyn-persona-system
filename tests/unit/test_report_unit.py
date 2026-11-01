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
        controller="xyn-01-xyn",
        execution_mode="STANDARD",
        routing={"specialists": [{"role": "xyn-14-aud"}]},
        specialist_runs=[{"role": "xyn-14-aud", "output": "ok"}],
        qa_runs=[{"reviewer": "xyn-13-test", "verdict": "PASS"}],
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
        controller="xyn-01-xyn",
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
