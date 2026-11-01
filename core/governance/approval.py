"""Scoped Persistent CTO Approval Store.

Checked before any dispatch or operational step requiring human authorization.
Supports grant, deny, expiry, revocation, and scope validation.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional

UTC_NOW = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")


def _to_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True)


class ApprovalStore:
    """Manages persistent human approvals backed by SQLite ledger."""

    def __init__(self, ledger: Any):
        self.ledger = ledger

    def request(
        self,
        *,
        authority: str = "cto",
        scope: str,
        target: str,
        environment: str = "local",
        permitted_scope: str = "",
        affected_files: Iterable[str] = (),
        risk: str = "",
        rollout: str = "",
        rollback: str = "",
        record_ref: str = "",
    ) -> str:
        """Create a pending approval request."""
        aid = "APPR-" + uuid.uuid4().hex[:12]
        now = UTC_NOW()
        with self.ledger.tx():
            self.ledger.con.execute(
                "INSERT INTO approvals(approval_id, authority, scope, target, environment, "
                "permitted_scope, affected_files, risk, rollback, duration, record_ref, state, "
                "expires_at, created_at, updated_at) "
                "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    aid,
                    authority,
                    scope,
                    target,
                    environment,
                    permitted_scope,
                    _to_json(list(affected_files)),
                    risk,
                    rollback,
                    rollout,
                    record_ref,
                    "PENDING",
                    None,
                    now,
                    now,
                ),
            )
            self.ledger.con.execute(
                "INSERT INTO ledger_events(task_id, at, actor, event, detail, evidence_ref) "
                "VALUES(?,?,?,?,?,?)",
                (scope, now, authority, "APPROVAL_REQUESTED", aid, target),
            )
        return aid

    def grant(self, approval_id: str, expires_at: Optional[str] = None) -> None:
        """Grant a pending approval."""
        now = UTC_NOW()
        with self.ledger.tx():
            cur = self.ledger.con.execute(
                "UPDATE approvals SET state='GRANTED', expires_at=?, updated_at=? "
                "WHERE approval_id=? AND state='PENDING'",
                (expires_at, now, approval_id),
            )
            if cur.rowcount == 0:
                raise ValueError(f"Approval {approval_id} not found or not PENDING")
            row = self.ledger.con.execute(
                "SELECT scope FROM approvals WHERE approval_id=?", (approval_id,)
            ).fetchone()
            scope = row[0] if row else ""
            self.ledger.con.execute(
                "INSERT INTO ledger_events(task_id, at, actor, event, detail, evidence_ref) "
                "VALUES(?,?,?,?,?,?)",
                (scope, now, "cto", "APPROVAL_GRANTED", approval_id, expires_at or "none"),
            )

    def deny(self, approval_id: str, reason: str = "") -> None:
        """Deny a pending approval."""
        now = UTC_NOW()
        with self.ledger.tx():
            cur = self.ledger.con.execute(
                "UPDATE approvals SET state='DENIED', updated_at=? "
                "WHERE approval_id=? AND state='PENDING'",
                (now, approval_id),
            )
            if cur.rowcount == 0:
                raise ValueError(f"Approval {approval_id} not found or not PENDING")
            row = self.ledger.con.execute(
                "SELECT scope FROM approvals WHERE approval_id=?", (approval_id,)
            ).fetchone()
            scope = row[0] if row else ""
            self.ledger.con.execute(
                "INSERT INTO ledger_events(task_id, at, actor, event, detail, evidence_ref) "
                "VALUES(?,?,?,?,?,?)",
                (scope, now, "cto", "APPROVAL_DENIED", approval_id, reason),
            )

    def revoke(self, approval_id: str, reason: str = "") -> None:
        """Revoke a previously granted approval."""
        now = UTC_NOW()
        with self.ledger.tx():
            cur = self.ledger.con.execute(
                "UPDATE approvals SET state='REVOKED', updated_at=? "
                "WHERE approval_id=? AND state='GRANTED'",
                (now, approval_id),
            )
            if cur.rowcount == 0:
                raise ValueError(f"Approval {approval_id} not found or not GRANTED")
            row = self.ledger.con.execute(
                "SELECT scope FROM approvals WHERE approval_id=?", (approval_id,)
            ).fetchone()
            scope = row[0] if row else ""
            self.ledger.con.execute(
                "INSERT INTO ledger_events(task_id, at, actor, event, detail, evidence_ref) "
                "VALUES(?,?,?,?,?,?)",
                (scope, now, "cto", "APPROVAL_REVOKED", approval_id, reason),
            )

    def is_approved(self, approval_id: str) -> bool:
        """Check whether an approval is currently active and not expired."""
        now = UTC_NOW()
        row = self.ledger.con.execute(
            "SELECT state, expires_at FROM approvals WHERE approval_id=?",
            (approval_id,),
        ).fetchone()
        if not row:
            return False
        state, expires_at = row[0], row[1]
        if state != "GRANTED":
            return False
        if expires_at and expires_at <= now:
            # Mark expired
            with self.ledger.tx():
                self.ledger.con.execute(
                    "UPDATE approvals SET state='EXPIRED', updated_at=? WHERE approval_id=?",
                    (now, approval_id),
                )
            return False
        return True
