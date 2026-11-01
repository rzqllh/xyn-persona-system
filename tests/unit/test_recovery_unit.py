"""Unit tests for recovery controller, stuck state detection, and side-effect blocks."""
from __future__ import annotations

import tempfile
import pathlib
import pytest
from core.evidence.ledger import Ledger
from core.orchestration.recovery import RecoveryController


@pytest.fixture
def recovery_env():
    with tempfile.TemporaryDirectory() as td:
        db_path = pathlib.Path(td) / "test_rec.db"
        leg = Ledger(db_path)
        rec = RecoveryController(leg, max_attempts=2)
        yield leg, rec
        leg.close()


def test_retry_blocked_by_side_effects(recovery_env):
    ledger, rec = recovery_env
    t = ledger.register_task(project_id="P-01", objective="Deploy pipeline", owner_role="xyn")
    tid = t["task_id"]
    d = ledger.dispatch_intent(task_id=tid)
    att = d["attempt_id"]

    # Record non-reversible side-effect
    rec.record_side_effect(tid, "deploy", "Deployed to production")
    assert rec.has_pending_side_effects(tid) is True

    # Retry must be rejected
    res = rec.retry(tid, att, "Process dropped")
    assert res["ok"] is False
    assert "pending side effects" in res["error"]


def test_retry_budget_exhaustion_escalates(recovery_env):
    ledger, rec = recovery_env
    t = ledger.register_task(project_id="P-01", objective="Compute stats", owner_role="xyn")
    tid = t["task_id"]
    d = ledger.dispatch_intent(task_id=tid)
    att = d["attempt_id"]

    # Attempt 1 -> Retry 1
    r1 = rec.retry(tid, att, "Fail 1")
    assert r1["ok"] is True
    att2 = r1["attempt_id"]

    # Attempt 2 -> Retry 2
    r2 = rec.retry(tid, att2, "Fail 2")
    assert r2["ok"] is True
    att3 = r2["attempt_id"]

    # Attempt 3 exceeds max_attempts (2) -> Escalate
    r3 = rec.retry(tid, att3, "Fail 3")
    assert r3["ok"] is False
    assert r3["error"] == "escalated"

    task = ledger.get_task(tid)
    assert task["state"] == "BLOCKED"
