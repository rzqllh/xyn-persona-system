"""Monitoring, Side-Effect Guarding, and Recovery Controller.

Detects stuck runs, missing results, inspects pending side-effects before any retry,
enforces attempt budgets, and escalates to human operator when budget is exhausted.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from ..governance.policy import SIDE_EFFECT_KINDS

UTC_NOW = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")


class RecoveryController:
    """Oversees fault detection, retry safety, and human escalation."""

    def __init__(self, ledger: Any, timeout_seconds: float = 60.0, max_attempts: int = 2):
        self.ledger = ledger
        self.timeout_seconds = timeout_seconds
        self.max_attempts = max_attempts

    def has_pending_side_effects(self, task_id: str) -> bool:
        """True when the task has recorded an external, non-reversible side effect."""
        rows = self.ledger.con.execute(
            "SELECT event, detail FROM ledger_events WHERE task_id=? AND event LIKE 'SIDE_EFFECT_%'",
            (task_id,),
        ).fetchall()
        for r in rows:
            kind = r["event"].replace("SIDE_EFFECT_", "").lower()
            if kind in SIDE_EFFECT_KINDS or r["detail"].lower() in SIDE_EFFECT_KINDS:
                return True
        return False

    def record_side_effect(self, task_id: str, kind: str, detail: str = "") -> None:
        """Record that a side-effecting action occurred."""
        self.ledger.record_event(
            task_id,
            "xyn",
            "SIDE_EFFECT_" + kind.upper(),
            detail or kind,
            "side-effect registry",
        )

    def scan(self) -> List[Dict[str, Any]]:
        """Classify non-terminal delegations as STUCK, LOST_RESULT, or OK."""
        out = []
        rows = self.ledger.con.execute(
            "SELECT * FROM delegations WHERE dispatch_state='DISPATCHED'"
        ).fetchall()
        for r in rows:
            info = dict(r)
            verdict = "OK"
            if r["child_terminal"] == "NO" and r["result_verified"] == "NO":
                verdict = "STUCK"
            elif r["child_terminal"] == "YES" and r["transport_delivered"] == "NO":
                verdict = "LOST_RESULT"
            elif r["transport_delivered"] == "YES" and r["parent_receipt"] == "NO":
                verdict = "DELIVERED_UNPROCESSED"
            elif r["result_verified"] == "NO" and r["child_terminal"] == "YES":
                verdict = "RESULT_MISMATCH"
            info["verdict"] = verdict
            out.append(info)
        return out

    def mark_stuck(self, task_id: str, attempt_id: str, reason: str) -> None:
        self.ledger.record_event(task_id, "xyn", "STUCK", reason, attempt_id)

    def mark_lost_result(self, task_id: str, attempt_id: str, reason: str) -> None:
        self.ledger.record_event(task_id, "xyn", "LOST_RESULT", reason, attempt_id)

    def retry(self, task_id: str, attempt_id: str, reason: str = "") -> Dict[str, Any]:
        """Retry only after verifying absence of unmitigated side-effects."""
        d = self.ledger.get_delegation(task_id, attempt_id)
        if not d:
            return {"ok": False, "error": "unknown attempt"}

        if self.has_pending_side_effects(task_id):
            self.ledger.record_event(
                task_id, "xyn", "RETRY_BLOCKED_SIDE_EFFECT", reason, attempt_id
            )
            return {"ok": False, "error": "pending side effects; reconcile before retry"}

        task_data = self.ledger.get_task(task_id) or {}
        attempts = task_data.get("attempts", 0)
        if attempts >= self.max_attempts:
            self.escalate(task_id, reason or "attempt budget exhausted")
            return {"ok": False, "error": "escalated"}

        new_attempt = "A-" + uuid.uuid4().hex[:12]
        now = UTC_NOW()
        with self.ledger.tx():
            self.ledger.con.execute(
                "UPDATE tasks SET attempts=?, state='RECOVERY_PENDING', last_error=?, updated_at=? "
                "WHERE task_id=?",
                (attempts + 1, reason, now, task_id),
            )
            self.ledger.con.execute(
                "INSERT INTO delegations(task_id, delegation_id, attempt_id, session_id, child_session_id, "
                "origin_session, idempotency_key, dispatch_state, created_at, updated_at) "
                "VALUES(?,?,?,?,?,?,?,?,?,?)",
                (
                    task_id,
                    d["delegation_id"],
                    new_attempt,
                    d["session_id"],
                    d["child_session_id"],
                    d["origin_session"],
                    "retry:" + attempt_id,
                    "INTENT",
                    now,
                    now,
                ),
            )
            self.ledger.con.execute(
                "INSERT INTO ledger_events(task_id, at, actor, event, detail, evidence_ref) "
                "VALUES(?,?,?,?,?,?)",
                (task_id, now, "xyn", "RETRY_SCHEDULED", f"{new_attempt} after {attempt_id}", reason),
            )
        return {"ok": True, "attempt_id": new_attempt}

    def escalate(self, task_id: str, reason: str) -> None:
        """Escalate to human operator / CTO and block task."""
        self.ledger.set_task_state(
            task_id,
            "BLOCKED",
            actor="xyn",
            detail="ESCALATION: " + reason,
            evidence_ref="recovery",
        )
        self.ledger.record_event(task_id, "xyn", "ESCALATION", reason, "after failed attempts")
