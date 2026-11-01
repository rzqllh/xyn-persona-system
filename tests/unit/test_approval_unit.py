"""Unit tests for persistent CTO approval store and lifecycle."""
from __future__ import annotations

import tempfile
import pathlib
import pytest
from core.evidence.ledger import Ledger
from core.governance.approval import ApprovalStore


@pytest.fixture
def approval_store():
    with tempfile.TemporaryDirectory() as td:
        db_path = pathlib.Path(td) / "test_appr.db"
        leg = Ledger(db_path)
        store = ApprovalStore(leg)
        yield leg, store
        leg.close()


def test_approval_lifecycle(approval_store):
    ledger, store = approval_store

    aid = store.request(
        scope="T-001",
        target="reboot-server",
        risk="High",
        rollback="none",
    )
    assert aid.startswith("APPR-")
    assert store.is_approved(aid) is False

    # Grant
    store.grant(aid)
    assert store.is_approved(aid) is True

    # Revoke
    store.revoke(aid, "security concern")
    assert store.is_approved(aid) is False


def test_approval_denial(approval_store):
    ledger, store = approval_store

    aid = store.request(scope="T-002", target="drop-table")
    store.deny(aid, "unauthorized operation")
    assert store.is_approved(aid) is False


def test_approval_expiry(approval_store):
    ledger, store = approval_store

    aid = store.request(scope="T-003", target="access-secrets")
    # Expired timestamp
    store.grant(aid, expires_at="2020-01-01T00:00:00Z")
    assert store.is_approved(aid) is False
