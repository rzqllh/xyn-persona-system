"""Unit tests for parent-mediated relay, ACK transitions, and secret redaction."""
from __future__ import annotations

import tempfile
import pathlib
import pytest
from core.evidence.ledger import Ledger
from core.orchestration.relay import Relay, _redact_secret


@pytest.fixture
def relay():
    with tempfile.TemporaryDirectory() as td:
        db_path = pathlib.Path(td) / "test_relay.db"
        leg = Ledger(db_path)
        rel = Relay(leg)
        yield rel
        leg.close()


def test_secret_redaction():
    text = "Here is my token: sk-1234567890abcdef and api_key=secretKeyVal"
    redacted = _redact_secret(text)
    assert "sk-1234567890abcdef" not in redacted
    assert "secretKeyVal" not in redacted
    assert "[REDACTED]" in redacted


def test_relay_send_and_ack(relay: Relay):
    msg = relay.send(
        from_role="xyn",
        to_role="res",
        kind="ASSIGN",
        summary="Research task",
    )
    mid = msg["message_id"]

    record = relay.get(mid)
    assert record is not None
    assert record["delivery_state"] == "CREATED"

    relay.mark_sent(mid)
    assert relay.get(mid)["delivery_state"] == "SENT"

    ack_res = relay.ack(mid)
    assert ack_res["delivery_state"] == "ACKED"
    assert relay.get(mid)["delivery_state"] == "ACKED"


def test_specialist_cannot_directly_message_cto(relay: Relay):
    with pytest.raises(PermissionError, match="must not contact the CTO directly"):
        relay.send(
            from_role="res",
            to_role="cto",
            kind="QUESTION",
            summary="Direct question to human",
        )
