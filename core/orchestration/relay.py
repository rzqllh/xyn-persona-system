"""Parent-Mediated Message Relay.

In multi-agent orchestration where arbitrary peer-to-peer communication is unverified,
Ritsuka mediates all message exchanges. Enforces typed envelopes, acknowledgment (ACK)
protocol, secret redaction, and CTO contact boundaries.
"""
from __future__ import annotations

import json
import re
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional

UTC_NOW = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")

_SECRET_CLEANUP = re.compile(r"(?i)(token|api[_-]?key|password|secret)\s*[:=]\s*\S+")


def _redact_secret(text: str) -> str:
    if not text:
        return text
    return _SECRET_CLEANUP.sub(r"\1=[REDACTED]", text)


def _to_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True)


class Relay:
    """Coordinates parent-mediated message envelopes and handoffs."""

    def __init__(self, ledger: Any):
        self.ledger = ledger

    def send(
        self,
        *,
        from_role: str,
        to_role: str,
        kind: str,
        task_id: Optional[str] = None,
        attempt_id: Optional[str] = None,
        summary: str = "",
        details: str = "",
        evidence: Iterable[str] = (),
        cc: Iterable[str] = (),
        priority: str = "P1",
        correlation_id: Optional[str] = None,
        idempotency_key: Optional[str] = None,
        reply_to: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Persist a typed message envelope."""
        # Policy: Specialists must not message the human owner/CTO directly
        if to_role == "cto" and from_role != "xyn":
            raise PermissionError("Specialists must not contact the CTO directly; route via Ritsuka (xyn)")

        msg_id = "M-" + uuid.uuid4().hex[:12]
        corr = correlation_id or ("C-" + uuid.uuid4().hex[:12])
        now = UTC_NOW()
        clean_summary = _redact_secret(summary)
        clean_details = _redact_secret(details)

        with self.ledger.tx():
            self.ledger.con.execute(
                "INSERT INTO messages(message_id, correlation_id, task_id, attempt_id, from_role, to_role, "
                "cc, kind, priority, summary, details, evidence, idempotency_key, reply_to, delivery_state, "
                "created_at, updated_at) "
                "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    msg_id,
                    corr,
                    task_id,
                    attempt_id,
                    from_role,
                    to_role,
                    _to_json(list(cc)),
                    kind,
                    priority,
                    clean_summary,
                    clean_details,
                    _to_json(list(evidence)),
                    idempotency_key,
                    reply_to,
                    "CREATED",
                    now,
                    now,
                ),
            )
        return {"message_id": msg_id, "correlation_id": corr}

    def ack(self, message_id: str) -> Dict[str, Any]:
        """Mark a message envelope as acknowledged by recipient."""
        now = UTC_NOW()
        with self.ledger.tx():
            self.ledger.con.execute(
                "UPDATE messages SET delivery_state='ACKED', acked_at=?, updated_at=? WHERE message_id=?",
                (now, now, message_id),
            )
        return {"message_id": message_id, "delivery_state": "ACKED"}

    def mark_sent(self, message_id: str) -> None:
        """Mark message as dispatched over transport."""
        now = UTC_NOW()
        with self.ledger.tx():
            self.ledger.con.execute(
                "UPDATE messages SET delivery_state='SENT', updated_at=? WHERE message_id=?",
                (now, message_id),
            )

    def get(self, message_id: str) -> Optional[Dict[str, Any]]:
        r = self.ledger.con.execute(
            "SELECT * FROM messages WHERE message_id=?", (message_id,)
        ).fetchone()
        return dict(r) if r else None

    def list_for_task(self, task_id: str) -> List[Dict[str, Any]]:
        return [
            dict(r)
            for r in self.ledger.con.execute(
                "SELECT message_id, from_role, to_role, kind, summary, delivery_state, created_at "
                "FROM messages WHERE task_id=? ORDER BY created_at",
                (task_id,),
            )
        ]

    def handoff(
        self,
        *,
        task_id: str,
        from_role: str,
        to_role: str,
        artifact_ref: str,
        revision: str,
        status: str = "RESULTED",
    ) -> Dict[str, Any]:
        """Record an artifact handoff between specialist roles."""
        hid = "H-" + uuid.uuid4().hex[:12]
        now = UTC_NOW()
        with self.ledger.tx():
            self.ledger.con.execute(
                "INSERT INTO handoffs(handoff_id, task_id, from_role, to_role, artifact_ref, revision, "
                "status, created_at, updated_at) VALUES(?,?,?,?,?,?,?,?,?)",
                (hid, task_id, from_role, to_role, artifact_ref, revision, status, now, now),
            )
            self.ledger.con.execute(
                "INSERT INTO ledger_events(task_id, at, actor, event, detail, evidence_ref) "
                "VALUES(?,?,?,?,?,?)",
                (task_id, now, from_role, "HANDOFF_" + status, f"{to_role}:{artifact_ref}", revision),
            )
        return {"handoff_id": hid, "status": status}

    def ack_handoff(self, handoff_id: str) -> None:
        now = UTC_NOW()
        with self.ledger.tx():
            self.ledger.con.execute(
                "UPDATE handoffs SET acked_at=?, updated_at=? WHERE handoff_id=?",
                (now, now, handoff_id),
            )
