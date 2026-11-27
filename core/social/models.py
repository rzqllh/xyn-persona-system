"""Social Intelligence Models: Intents, Relationships, and Interpersonal Dynamics."""
from __future__ import annotations

import dataclasses
import enum
import time
import uuid
from typing import Dict, List, Optional, Tuple


class SocialAction(str, enum.Enum):
    SPEAK = "speak"
    MOVE = "move"
    INVITE = "invite"
    DECLINE = "decline"
    POSTPONE = "postpone"
    REST = "rest"
    OBSERVE = "observe"
    LEAVE = "leave"
    JOIN_GROUP = "join_group"


class IntentStatus(str, enum.Enum):
    PROPOSED = "proposed"
    VALIDATED = "validated"
    REJECTED = "rejected"
    EXPIRED = "expired"
    COMMITTED = "committed"


@dataclasses.dataclass
class SocialIntent:
    intent_id: str
    actor_id: str
    action: SocialAction
    world_version_seen: int
    status: IntentStatus = IntentStatus.PROPOSED
    target_id: Optional[str] = None
    room_id: Optional[str] = None
    reason_summary: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "intent_id": self.intent_id,
            "actor_id": self.actor_id,
            "action": self.action.value,
            "world_version_seen": self.world_version_seen,
            "status": self.status.value,
            "target_id": self.target_id,
            "room_id": self.room_id,
            "reason_summary": self.reason_summary,
        }


@dataclasses.dataclass
class RelationshipEdge:
    source_id: str
    target_id: str
    affinity: float = 0.0      # -1.0 (antipathetic) to 1.0 (deeply warm)
    trust: float = 0.5         # 0.0 (distrustful) to 1.0 (complete trust)
    familiarity: float = 0.1   # 0.0 (strangers) to 1.0 (lifelong companions)
    interaction_count: int = 0
    causal_history: List[str] = dataclasses.field(default_factory=list)

    def record_interaction(self, event_description: str, affinity_delta: float = 0.05, trust_delta: float = 0.02) -> None:
        self.interaction_count += 1
        self.affinity = max(-1.0, min(1.0, self.affinity + affinity_delta))
        self.trust = max(0.0, min(1.0, self.trust + trust_delta))
        self.familiarity = min(1.0, self.familiarity + 0.05)
        self.causal_history.append(f"{event_description} (affinity={self.affinity:.2f})")


class RelationshipGraph:
    """Directed asymmetric relationship graph between personas (SOC-03) with SQLite persistence."""

    SCHEMA = """
    CREATE TABLE IF NOT EXISTS relationship_edges (
        source_id TEXT NOT NULL,
        target_id TEXT NOT NULL,
        affinity REAL NOT NULL,
        trust REAL NOT NULL,
        familiarity REAL NOT NULL,
        interaction_count INTEGER NOT NULL,
        causal_history_json TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        PRIMARY KEY (source_id, target_id)
    );
    CREATE INDEX IF NOT EXISTS idx_rel_source ON relationship_edges(source_id);
    """

    def __init__(self, db_path: Optional[str] = None, *, con: Optional[sqlite3.Connection] = None):
        import datetime
        import json
        import sqlite3
        import threading

        self.db_path = db_path
        self._lock = threading.RLock()
        self.con = con
        if self.con is None and db_path:
            self.con = sqlite3.connect(db_path, check_same_thread=False)
            self.con.row_factory = sqlite3.Row

        # Key: (source_id, target_id)
        self._edges: Dict[Tuple[str, str], RelationshipEdge] = {}

        if self.con:
            with self._lock, self.con:
                self.con.executescript(self.SCHEMA)
            self._load_from_db()

    def _load_from_db(self) -> None:
        import json
        if not self.con:
            return
        with self._lock:
            cur = self.con.execute("SELECT * FROM relationship_edges")
            for row in cur.fetchall():
                key = (row["source_id"], row["target_id"])
                self._edges[key] = RelationshipEdge(
                    source_id=row["source_id"],
                    target_id=row["target_id"],
                    affinity=float(row["affinity"]),
                    trust=float(row["trust"]),
                    familiarity=float(row["familiarity"]),
                    interaction_count=int(row["interaction_count"]),
                    causal_history=json.loads(row["causal_history_json"]),
                )

    def get_relationship(self, source_id: str, target_id: str) -> RelationshipEdge:
        key = (source_id, target_id)
        if key not in self._edges:
            self._edges[key] = RelationshipEdge(source_id=source_id, target_id=target_id)
            if self.con:
                self._persist_edge(self._edges[key])
        return self._edges[key]

    def _persist_edge(self, edge: RelationshipEdge) -> None:
        import datetime
        import json
        if not self.con:
            return
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        with self._lock, self.con:
            self.con.execute(
                "INSERT INTO relationship_edges(source_id, target_id, affinity, trust, familiarity, "
                "interaction_count, causal_history_json, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?) "
                "ON CONFLICT(source_id, target_id) DO UPDATE SET "
                "affinity=excluded.affinity, trust=excluded.trust, familiarity=excluded.familiarity, "
                "interaction_count=excluded.interaction_count, causal_history_json=excluded.causal_history_json, "
                "updated_at=excluded.updated_at",
                (
                    edge.source_id,
                    edge.target_id,
                    edge.affinity,
                    edge.trust,
                    edge.familiarity,
                    edge.interaction_count,
                    json.dumps(edge.causal_history),
                    now,
                ),
            )

    def record_interaction(
        self,
        from_persona: str,
        to_persona: str,
        reason: str,
        affinity_delta: float = 0.05,
        trust_delta: float = 0.02,
    ) -> None:
        edge = self.get_relationship(from_persona, to_persona)
        edge.record_interaction(reason, affinity_delta, trust_delta)
        if self.con:
            self._persist_edge(edge)

    def close(self) -> None:
        """Close database connection."""
        if self.con:
            with self._lock:
                self.con.close()
                self.con = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            f"{s}->{t}": {
                "affinity": round(edge.affinity, 2),
                "trust": round(edge.trust, 2),
                "familiarity": round(edge.familiarity, 2),
                "interactions": edge.interaction_count,
            }
            for (s, t), edge in self._edges.items()
        }
