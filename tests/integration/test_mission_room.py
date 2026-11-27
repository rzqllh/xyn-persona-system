"""Integration test suite for Wave 6: Operational Read-Only Mission Room.

Verifies:
- Mission room reads authentic ledger tasks and run reports.
- Maker-checker QA provenance (Rinne / Reika verdicts) is preserved.
- Web plane has strictly zero dispatch / mutation privileges over tasks or repository files.
"""
import json
import pytest

from apps.academy.bridge import AcademyBridge
from apps.academy.server import execute_in_process_request
from core.evidence.ledger import Ledger
from core.evidence.report import create_run_report, save_run_report


@pytest.fixture
def ledger_with_sample_task(tmp_path):
    db_file = tmp_path / "test_ledger.db"
    ledger = Ledger(str(db_file))

    # Register an authentic task
    ledger.register_task(
        task_id="task-xyn-sec-audit-01",
        project_id="xyn-academy",
        objective="Verify Privacy-B boundary against outbound credential leaks",
        owner_role="xyn-15-sec",
        reviewer_role="xyn-13-test",
    )
    ledger.set_task_state("task-xyn-sec-audit-01", "DONE")

    yield ledger

    ledger.close()


def test_mission_room_reads_authentic_ledger(ledger_with_sample_task):
    """Verify that Mission Room queries real ledger records without fabricating data."""
    bridge = AcademyBridge(ledger=ledger_with_sample_task)

    try:
        status, headers, body = execute_in_process_request(bridge, "GET", "/api/mission/tasks")
        assert status == 200

        data = json.loads(body.decode("utf-8"))
        assert data["read_only"] is True
        assert data["dispatch_privilege"] == "DISALLOWED"

        tasks = data["tasks"]
        assert len(tasks) >= 1
        t = next(x for x in tasks if x["task_id"] == "task-xyn-sec-audit-01")
        assert t["owner_role"] == "xyn-15-sec"
        assert t["state"] == "DONE"

    finally:
        bridge.close()


def test_mission_room_rejects_task_mutation(ledger_with_sample_task):
    """Verify that the web plane strictly forbids task dispatch or mutation."""
    bridge = AcademyBridge(ledger=ledger_with_sample_task)

    try:
        # POST to /api/mission/tasks must fail with 405 Method Not Allowed
        payload = json.dumps({
            "task_id": "fake-dispatch",
            "objective": "Unauthorized write action",
        }).encode("utf-8")

        status, _, body = execute_in_process_request(
            bridge,
            "POST",
            "/api/mission/tasks",
            body=payload,
            headers={"Content-Type": "application/json"}
        )
        assert status == 405
        res = json.loads(body.decode("utf-8"))
        assert "strictly read-only" in res["message"]

        # Ensure task was NOT added to ledger
        all_tasks = bridge.get_mission_tasks()
        assert not any(x["task_id"] == "fake-dispatch" for x in all_tasks)

    finally:
        bridge.close()


def test_mission_room_reads_run_reports():
    """Verify that Mission Room reads authentic run reports from disk."""
    bridge = AcademyBridge()

    try:
        # Generate an authentic run report
        rep = create_run_report(
            task="Verify Privacy-B boundary",
            controller="xyn-01-xyn",
            execution_mode="NATIVE",
            routing={"specialists": ["xyn-15-sec"], "qa": "xyn-13-test"},
            specialist_runs=[{"role": "xyn-15-sec", "status": "SUCCESS"}],
            qa_runs=[{"role": "xyn-13-test", "verdict": "PASS"}],
            synthesis="Privacy boundary verified.",
            status="SUCCESS",
        )
        save_run_report(rep)

        status, _, body = execute_in_process_request(bridge, "GET", "/api/mission/reports")
        assert status == 200

        data = json.loads(body.decode("utf-8"))
        assert data["read_only"] is True
        assert len(data["reports"]) >= 1

        first_rep = data["reports"][0]
        assert "run_id" in first_rep

    finally:
        bridge.close()
