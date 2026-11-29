"""Durable Task Ledger with task-delegation-session-attempt correlation.

Provides SQLite-backed persistence with WAL mode, transaction isolation,
idempotent dispatch, verifiable cryptographic digests, and event audits.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import threading
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional

UTC_NOW = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")


def _to_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True)


def _from_json(s: Optional[str], default: Any) -> Any:
    if not s:
        return default
    try:
        return json.loads(s)
    except Exception:
        return default


def digest_of(obj: Any) -> str:
    """Deterministic sha256 over the canonical JSON encoding."""
    return hashlib.sha256(_to_json(obj).encode("utf-8")).hexdigest()


SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
  task_id TEXT PRIMARY KEY,
  parent_task_id TEXT,
  project_id TEXT NOT NULL,
  objective TEXT NOT NULL,
  scope_in TEXT NOT NULL DEFAULT '[]',
  scope_out TEXT NOT NULL DEFAULT '[]',
  acceptance_criteria TEXT NOT NULL DEFAULT '[]',
  definition_of_done TEXT NOT NULL DEFAULT '[]',
  owner_role TEXT NOT NULL,
  reviewer_role TEXT,
  tester_role TEXT,
  security_role TEXT,
  depends_on TEXT NOT NULL DEFAULT '[]',
  priority TEXT NOT NULL DEFAULT 'P2',
  approval_id TEXT,
  state TEXT NOT NULL DEFAULT 'PENDING',
  attempts INTEGER NOT NULL DEFAULT 0,
  artifact_refs TEXT NOT NULL DEFAULT '[]',
  evidence_refs TEXT NOT NULL DEFAULT '[]',
  checkpoint_ref TEXT,
  last_error TEXT,
  next_action TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS delegations (
  task_id TEXT NOT NULL,
  delegation_id TEXT,
  attempt_id TEXT NOT NULL,
  session_id TEXT,
  child_session_id TEXT,
  origin_session TEXT,
  idempotency_key TEXT,
  dispatch_state TEXT NOT NULL DEFAULT 'INTENT',
  child_terminal TEXT NOT NULL DEFAULT 'NO',
  transport_delivered TEXT NOT NULL DEFAULT 'NO',
  parent_receipt TEXT NOT NULL DEFAULT 'NO',
  result_verified TEXT NOT NULL DEFAULT 'NO',
  ledger_committed TEXT NOT NULL DEFAULT 'NO',
  cto_reported TEXT NOT NULL DEFAULT 'NO',
  result_json TEXT,
  digest TEXT,
  expected_digest TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  UNIQUE(task_id, attempt_id),
  FOREIGN KEY(task_id) REFERENCES tasks(task_id)
);
CREATE TABLE IF NOT EXISTS ledger_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  task_id TEXT NOT NULL,
  at TEXT NOT NULL,
  actor TEXT NOT NULL,
  event TEXT NOT NULL,
  detail TEXT NOT NULL DEFAULT '',
  evidence_ref TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS messages (
  message_id TEXT PRIMARY KEY,
  correlation_id TEXT NOT NULL,
  task_id TEXT,
  attempt_id TEXT,
  from_role TEXT NOT NULL,
  to_role TEXT NOT NULL,
  cc TEXT NOT NULL DEFAULT '[]',
  kind TEXT NOT NULL,
  priority TEXT NOT NULL DEFAULT 'P1',
  summary TEXT NOT NULL,
  details TEXT NOT NULL DEFAULT '',
  evidence TEXT NOT NULL DEFAULT '[]',
  idempotency_key TEXT,
  reply_to TEXT,
  delivery_state TEXT NOT NULL DEFAULT 'CREATED',
  acked_at TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS handoffs (
  handoff_id TEXT PRIMARY KEY,
  task_id TEXT NOT NULL,
  from_role TEXT NOT NULL,
  to_role TEXT NOT NULL,
  artifact_ref TEXT NOT NULL,
  revision TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'RESULTED',
  acked_at TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS approvals (
  approval_id TEXT PRIMARY KEY,
  authority TEXT NOT NULL DEFAULT 'cto',
  scope TEXT NOT NULL,
  target TEXT NOT NULL,
  environment TEXT NOT NULL DEFAULT 'local',
  permitted_scope TEXT NOT NULL,
  affected_files TEXT NOT NULL DEFAULT '[]',
  risk TEXT NOT NULL DEFAULT '',
  rollback TEXT NOT NULL DEFAULT '',
  duration TEXT NOT NULL DEFAULT '',
  record_ref TEXT NOT NULL DEFAULT '',
  state TEXT NOT NULL DEFAULT 'PENDING',
  expires_at TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_events_task ON ledger_events(task_id, at);
CREATE INDEX IF NOT EXISTS idx_delegations_task ON delegations(task_id);
CREATE INDEX IF NOT EXISTS idx_messages_task ON messages(task_id);
"""


class Ledger:
    """SQLite-backed durable task ledger."""

    def __init__(self, db_path: str | Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self.con = sqlite3.connect(
            str(self.db_path),
            timeout=15,
            isolation_level=None,
            check_same_thread=False,
        )
        self.con.row_factory = sqlite3.Row
        self.con.execute("PRAGMA busy_timeout=15000")
        self.con.execute("PRAGMA journal_mode=WAL")
        self.con.execute("PRAGMA synchronous=FULL")
        self.con.executescript(SCHEMA)

    def close(self) -> None:
        try:
            with self._lock:
                self.con.close()
        except Exception:
            pass

    # -- transactions -----------------------------------------------------
    @contextmanager
    def tx(self):
        with self._lock:
            self.con.execute("BEGIN IMMEDIATE")
            try:
                yield
                self.con.execute("COMMIT")
            except Exception:
                self.con.execute("ROLLBACK")
                raise

    # -- events -----------------------------------------------------------
    def record_event(
        self,
        task_id: str,
        actor: str,
        event: str,
        detail: str | Callable[[], str] = "",
        evidence_ref: str = "",
        *,
        validate: Callable[[List[Dict[str, Any]]], None] | None = None,
    ) -> None:
        """Append an event, optionally validating history in the same write transaction."""
        with self.tx():
            if validate is not None:
                validate(self.list_events(task_id))
            body = detail() if callable(detail) else detail
            self.con.execute(
                "INSERT INTO ledger_events(task_id, at, actor, event, detail, evidence_ref)"
                " VALUES(?,?,?,?,?,?)",
                (task_id, UTC_NOW(), actor, event, body[:3000], evidence_ref[:1000]),
            )

    # -- tasks ------------------------------------------------------------
    def register_task(
        self,
        *,
        task_id: Optional[str] = None,
        project_id: str,
        objective: str,
        owner_role: str,
        scope_in: Iterable[str] = (),
        scope_out: Iterable[str] = (),
        acceptance_criteria: Iterable[str] = (),
        definition_of_done: Iterable[str] = (),
        parent_task_id: Optional[str] = None,
        reviewer_role: Optional[str] = None,
        tester_role: Optional[str] = None,
        security_role: Optional[str] = None,
        depends_on: Iterable[str] = (),
        priority: str = "P2",
        approval_id: Optional[str] = None,
        next_action: str = "",
    ) -> Dict[str, Any]:
        tid = task_id or ("T-" + uuid.uuid4().hex[:12])
        now = UTC_NOW()
        with self.tx():
            self.con.execute(
                "INSERT INTO tasks(task_id, parent_task_id, project_id, objective, scope_in, scope_out,"
                "acceptance_criteria, definition_of_done, owner_role, reviewer_role, tester_role,"
                "security_role, depends_on, priority, approval_id, state, attempts, artifact_refs,"
                "evidence_refs, checkpoint_ref, last_error, next_action, created_at, updated_at)"
                " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,0,'[]','[]',NULL,NULL,?,?,?)",
                (
                    tid,
                    parent_task_id,
                    project_id,
                    objective,
                    _to_json(list(scope_in)),
                    _to_json(list(scope_out)),
                    _to_json(list(acceptance_criteria)),
                    _to_json(list(definition_of_done)),
                    owner_role,
                    reviewer_role,
                    tester_role,
                    security_role,
                    _to_json(list(depends_on)),
                    priority,
                    approval_id,
                    "PENDING",
                    next_action,
                    now,
                    now,
                ),
            )
            self.con.execute(
                "INSERT INTO ledger_events(task_id, at, actor, event, detail, evidence_ref) "
                "VALUES(?,?,?,?,?,?)",
                (tid, now, "xyn", "TASK_REGISTERED", objective, ""),
            )
        return {"task_id": tid, "created": True}

    def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        r = self.con.execute("SELECT * FROM tasks WHERE task_id=?", (task_id,)).fetchone()
        return dict(r) if r else None

    def set_task_state(
        self,
        task_id: str,
        new_state: str,
        actor: str = "xyn",
        detail: str = "",
        evidence_ref: str = "",
    ) -> None:
        now = UTC_NOW()
        with self.tx():
            self.con.execute(
                "UPDATE tasks SET state=?, updated_at=? WHERE task_id=?",
                (new_state, now, task_id),
            )
            self.con.execute(
                "INSERT INTO ledger_events(task_id, at, actor, event, detail, evidence_ref) "
                "VALUES(?,?,?,?,?,?)",
                (task_id, now, actor, "TASK_" + new_state, detail, evidence_ref),
            )

    def add_artifact(self, task_id: str, ref: str) -> None:
        with self.tx():
            r = self.con.execute(
                "SELECT artifact_refs FROM tasks WHERE task_id=?", (task_id,)
            ).fetchone()
            refs = _from_json(r["artifact_refs"], [])
            if ref not in refs:
                refs.append(ref)
                self.con.execute(
                    "UPDATE tasks SET artifact_refs=?, updated_at=? WHERE task_id=?",
                    (_to_json(refs), UTC_NOW(), task_id),
                )

    def add_evidence(self, task_id: str, ref: str) -> None:
        with self.tx():
            r = self.con.execute(
                "SELECT evidence_refs FROM tasks WHERE task_id=?", (task_id,)
            ).fetchone()
            refs = _from_json(r["evidence_refs"], [])
            if ref not in refs:
                refs.append(ref)
                self.con.execute(
                    "UPDATE tasks SET evidence_refs=?, updated_at=? WHERE task_id=?",
                    (_to_json(refs), UTC_NOW(), task_id),
                )

    # -- delegation correlation (idempotent) ------------------------------
    def dispatch_intent(
        self,
        *,
        task_id: str,
        attempt_id: Optional[str] = None,
        delegation_id: Optional[str] = None,
        session_id: Optional[str] = None,
        child_session_id: Optional[str] = None,
        origin_session: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Idempotent dispatch: same idempotency_key returns the existing attempt."""
        key = idempotency_key or ("auto:" + task_id + ":" + (attempt_id or ""))
        with self.tx():
            existing = self.con.execute(
                "SELECT * FROM delegations WHERE task_id=? AND idempotency_key=?", (task_id, key)
            ).fetchone()
            if existing:
                return {"attempt_id": existing["attempt_id"], "created": False}
            aid = attempt_id or ("A-" + uuid.uuid4().hex[:12])
            now = UTC_NOW()
            self.con.execute(
                "INSERT INTO delegations(task_id, delegation_id, attempt_id, session_id, "
                "child_session_id, origin_session, idempotency_key, dispatch_state, created_at, updated_at) "
                "VALUES(?,?,?,?,?,?,?,'INTENT',?,?)",
                (task_id, delegation_id, aid, session_id, child_session_id, origin_session, key, now, now),
            )
            self.con.execute(
                "INSERT INTO ledger_events(task_id, at, actor, event, detail, evidence_ref) "
                "VALUES(?,?,?,?,?,?)",
                (task_id, now, "xyn", "DISPATCH_INTENT", aid, delegation_id or ""),
            )
            return {"attempt_id": aid, "created": True}

    def correlate(
        self,
        task_id: str,
        attempt_id: str,
        *,
        delegation_id: Optional[str] = None,
        session_id: Optional[str] = None,
        child_session_id: Optional[str] = None,
        origin_session: Optional[str] = None,
    ) -> None:
        with self.tx():
            self.con.execute(
                "UPDATE delegations SET delegation_id=COALESCE(?,delegation_id), "
                "session_id=COALESCE(?,session_id), child_session_id=COALESCE(?,child_session_id), "
                "origin_session=COALESCE(?,origin_session), dispatch_state='DISPATCHED', updated_at=? "
                "WHERE task_id=? AND attempt_id=?",
                (delegation_id, session_id, child_session_id, origin_session, UTC_NOW(), task_id, attempt_id),
            )
            self.con.execute(
                "INSERT INTO ledger_events(task_id, at, actor, event, detail, evidence_ref) "
                "VALUES(?,?,?,?,?,?)",
                (task_id, UTC_NOW(), "xyn", "DISPATCHED", attempt_id, delegation_id or ""),
            )

    def set_delegation_state(self, task_id: str, attempt_id: str, **fields: str) -> None:
        allowed = {
            "child_terminal",
            "transport_delivered",
            "parent_receipt",
            "result_verified",
            "ledger_committed",
            "cto_reported",
        }
        sets = {k: v for k, v in fields.items() if k in allowed}
        if not sets:
            return
        cols = ", ".join(f"{k}=?" for k in sets)
        with self.tx():
            self.con.execute(
                f"UPDATE delegations SET {cols}, updated_at=? WHERE task_id=? AND attempt_id=?",
                (*sets.values(), UTC_NOW(), task_id, attempt_id),
            )

    def commit_result(
        self,
        task_id: str,
        attempt_id: str,
        result: Any,
        expected_digest: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Store result, verify digest, mark verified only on match."""
        d = digest_of(result)
        verified = (expected_digest is None) or (d == expected_digest)
        with self.tx():
            self.con.execute(
                "UPDATE delegations SET result_json=?, digest=?, expected_digest=?, "
                "result_verified=?, ledger_committed=?, updated_at=? WHERE task_id=? AND attempt_id=?",
                (
                    _to_json(result),
                    d,
                    expected_digest,
                    "YES" if verified else "NO",
                    "YES" if verified else "NO",
                    UTC_NOW(),
                    task_id,
                    attempt_id,
                ),
            )
            self.con.execute(
                "INSERT INTO ledger_events(task_id, at, actor, event, detail, evidence_ref) "
                "VALUES(?,?,?,?,?,?)",
                (
                    task_id,
                    UTC_NOW(),
                    "xyn",
                    "RESULT_" + ("VERIFIED" if verified else "MISMATCH"),
                    attempt_id,
                    d,
                ),
            )
        return {"digest": d, "expected_digest": expected_digest, "verified": verified}

    def mark_parent_receipt(self, task_id: str, attempt_id: str) -> None:
        self.set_delegation_state(task_id, attempt_id, parent_receipt="YES")

    def mark_transport_delivered(self, task_id: str, attempt_id: str) -> None:
        self.set_delegation_state(task_id, attempt_id, transport_delivered="YES")

    def mark_child_terminal(self, task_id: str, attempt_id: str) -> None:
        self.set_delegation_state(task_id, attempt_id, child_terminal="YES")

    def mark_cto_reported(self, task_id: str, attempt_id: str) -> None:
        self.set_delegation_state(task_id, attempt_id, cto_reported="YES")

    def get_delegation(self, task_id: str, attempt_id: str) -> Optional[Dict[str, Any]]:
        r = self.con.execute(
            "SELECT * FROM delegations WHERE task_id=? AND attempt_id=?",
            (task_id, attempt_id),
        ).fetchone()
        return dict(r) if r else None

    def list_tasks(self) -> List[Dict[str, Any]]:
        with self._lock:
            return [
                dict(r)
                for r in self.con.execute(
                    "SELECT task_id, project_id, objective, owner_role, reviewer_role, state, updated_at "
                    "FROM tasks ORDER BY updated_at DESC"
                )
            ]

    def list_events(self, task_id: str) -> List[Dict[str, Any]]:
        with self._lock:
            return [
                dict(r)
                for r in self.con.execute(
                    "SELECT at, actor, event, detail, evidence_ref FROM ledger_events "
                    "WHERE task_id=? ORDER BY id",
                    (task_id,),
                )
            ]
