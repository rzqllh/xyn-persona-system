"""Unit tests for SQLite-backed durable ledger, idempotency, and digests."""
from __future__ import annotations

import tempfile
import pathlib
import pytest
from core.evidence.ledger import Ledger, digest_of


@pytest.fixture
def ledger():
    with tempfile.TemporaryDirectory() as td:
        db_path = pathlib.Path(td) / "test_ledger.db"
        leg = Ledger(db_path)
        yield leg
        leg.close()


def test_register_and_get_task(ledger: Ledger):
    res = ledger.register_task(
        project_id="P-01",
        objective="Test objective",
        owner_role="xyn",
        scope_in=["scopeA"],
    )
    tid = res["task_id"]
    task = ledger.get_task(tid)
    assert task is not None
    assert task["project_id"] == "P-01"
    assert task["objective"] == "Test objective"
    assert task["state"] == "PENDING"


def test_idempotent_dispatch_intent(ledger: Ledger):
    res1 = ledger.register_task(project_id="P-01", objective="Obj", owner_role="xyn")
    tid = res1["task_id"]

    d1 = ledger.dispatch_intent(task_id=tid, idempotency_key="key-123")
    assert d1["created"] is True
    att1 = d1["attempt_id"]

    # Same idempotency key returns existing attempt
    d2 = ledger.dispatch_intent(task_id=tid, idempotency_key="key-123")
    assert d2["created"] is False
    assert d2["attempt_id"] == att1


def test_commit_result_and_digest(ledger: Ledger):
    t = ledger.register_task(project_id="P-01", objective="Obj", owner_role="xyn")
    tid = t["task_id"]
    d = ledger.dispatch_intent(task_id=tid)
    att = d["attempt_id"]

    data = {"metric": 42, "status": "ok"}
    expected = digest_of(data)

    res = ledger.commit_result(tid, att, data, expected_digest=expected)
    assert res["verified"] is True

    # Bad digest mismatch
    res_bad = ledger.commit_result(tid, att, data, expected_digest="00000000000000")
    assert res_bad["verified"] is False
