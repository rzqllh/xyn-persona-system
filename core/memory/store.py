"""Subjective Memory Store and Personality Evolution Management (MEM-01, MEM-02, MEM-03)."""
from __future__ import annotations

import datetime
import json
import sqlite3
import threading
import uuid
from typing import Any, Dict, List, Optional

from .models import PersonalityEvolution, SubjectiveMemory


class MemoryAccessDeniedError(PermissionError):
    """Raised when an unauthorized agent attempts to read private cognitive memories (MEM-01)."""
    pass


class InvalidEvolutionError(ValueError):
    """Raised when personality evolution lacks empirical grounding or violates canon immutables (MEM-03)."""
    pass


class MemoryStore:
    """SQLite-backed subjective memory store enforcing privacy boundaries and canon immutability."""

    SCHEMA = """
    CREATE TABLE IF NOT EXISTS subjective_memories (
        memory_id TEXT PRIMARY KEY,
        character_id TEXT NOT NULL,
        recalled_event_ids_json TEXT NOT NULL,
        interpretation TEXT NOT NULL,
        confidence REAL NOT NULL,
        visibility TEXT NOT NULL,
        recorded_at TEXT NOT NULL,
        correction_of TEXT,
        privacy_provenance TEXT NOT NULL
    );

    CREATE INDEX IF NOT EXISTS idx_mem_char ON subjective_memories(character_id);
    CREATE INDEX IF NOT EXISTS idx_mem_vis ON subjective_memories(visibility);

    CREATE TABLE IF NOT EXISTS personality_evolutions (
        evolution_id TEXT PRIMARY KEY,
        character_id TEXT NOT NULL,
        effective_at TEXT NOT NULL,
        trait TEXT NOT NULL,
        before_description TEXT NOT NULL,
        after_description TEXT NOT NULL,
        supporting_events_json TEXT NOT NULL,
        owner_influence INTEGER NOT NULL,
        status TEXT NOT NULL,
        canon_immutables_checked INTEGER NOT NULL
    );

    CREATE INDEX IF NOT EXISTS idx_evo_char ON personality_evolutions(character_id);
    """

    def __init__(self, db_path: str = ":memory:"):
        self.db_path = db_path
        self.con = sqlite3.connect(db_path, check_same_thread=False)
        self.con.row_factory = sqlite3.Row
        self._lock = threading.RLock()
        self._init_db()

    def _init_db(self) -> None:
        with self._lock, self.con:
            self.con.executescript(self.SCHEMA)

    def record_memory(
        self,
        *,
        character_id: str,
        recalled_event_ids: List[str],
        interpretation: str,
        confidence: float = 0.8,
        visibility: str = "private_self",
        correction_of: Optional[str] = None,
        privacy_provenance: str = "fictional_private",
        recorded_at: Optional[str] = None,
    ) -> SubjectiveMemory:
        """Record a character's subjective interpretation of events."""
        memory_id = "MEM-" + uuid.uuid4().hex[:10]
        rec_time = recorded_at or datetime.datetime.now(datetime.timezone.utc).isoformat()
        events_json = json.dumps(recalled_event_ids)

        memory = SubjectiveMemory(
            memory_id=memory_id,
            character_id=character_id,
            recalled_event_ids=recalled_event_ids,
            interpretation=interpretation,
            confidence=confidence,
            visibility=visibility,
            recorded_at=rec_time,
            correction_of=correction_of,
            privacy_provenance=privacy_provenance,
        )

        with self._lock, self.con:
            self.con.execute(
                "INSERT INTO subjective_memories(memory_id, character_id, recalled_event_ids_json, "
                "interpretation, confidence, visibility, recorded_at, correction_of, privacy_provenance) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    memory_id,
                    character_id,
                    events_json,
                    interpretation,
                    confidence,
                    visibility,
                    rec_time,
                    correction_of,
                    privacy_provenance,
                ),
            )
        return memory

    def get_character_memories(
        self,
        character_id: str,
        caller_id: str,
    ) -> List[SubjectiveMemory]:
        """Query memories enforcing private cognitive boundary (MEM-01).

        Only the owner persona (character_id == caller_id) may read private_self memories.
        Other callers may only read shared/public memories.
        """
        with self._lock:
            cur = self.con.execute(
                "SELECT * FROM subjective_memories WHERE character_id=? ORDER BY recorded_at ASC",
                (character_id,),
            )
            rows = cur.fetchall()

            memories: List[SubjectiveMemory] = []
            for row in rows:
                vis = row["visibility"]
                # Boundary check (MEM-01)
                if caller_id != character_id and vis == "private_self":
                    continue

                memories.append(
                    SubjectiveMemory(
                        memory_id=row["memory_id"],
                        character_id=row["character_id"],
                        recalled_event_ids=json.loads(row["recalled_event_ids_json"]),
                        interpretation=row["interpretation"],
                        confidence=row["confidence"],
                        visibility=vis,
                        recorded_at=row["recorded_at"],
                        correction_of=row["correction_of"],
                        privacy_provenance=row["privacy_provenance"],
                    )
                )
            return memories

    def get_memory(self, memory_id: str, caller_id: str) -> SubjectiveMemory:
        """Fetch a specific memory, raising MemoryAccessDeniedError on boundary violation (MEM-01)."""
        with self._lock:
            cur = self.con.execute("SELECT * FROM subjective_memories WHERE memory_id=?", (memory_id,))
            row = cur.fetchone()
            if not row:
                raise KeyError(f"Memory '{memory_id}' not found")

            char_id = row["character_id"]
            vis = row["visibility"]
            if caller_id != char_id and vis == "private_self":
                raise MemoryAccessDeniedError(
                    f"Access Denied (MEM-01): Persona '{caller_id}' cannot read private memory '{memory_id}' of persona '{char_id}'."
                )

            return SubjectiveMemory(
                memory_id=row["memory_id"],
                character_id=char_id,
                recalled_event_ids=json.loads(row["recalled_event_ids_json"]),
                interpretation=row["interpretation"],
                confidence=row["confidence"],
                visibility=vis,
                recorded_at=row["recorded_at"],
                correction_of=row["correction_of"],
                privacy_provenance=row["privacy_provenance"],
            )

    def verify_memory_vs_event(
        self,
        memory: SubjectiveMemory,
        world_engine: Any,
    ) -> Dict[str, Any]:
        """Verify subjective memory against factual world log without mutating log (MEM-02)."""
        # Snapshot state before check
        cur_version = world_engine.world_version

        factual_events = []
        for eid in memory.recalled_event_ids:
            with world_engine._lock:
                cur = world_engine.con.execute(
                    "SELECT event_id, world_version, occurred_at, actor_id, event_type, room_id, payload_json "
                    "FROM world_events WHERE event_id=?",
                    (eid,),
                )
                row = cur.fetchone()
                if row:
                    factual_events.append({
                        "event_id": row["event_id"],
                        "actor_id": row["actor_id"],
                        "event_type": row["event_type"],
                        "room_id": row["room_id"],
                        "payload": json.loads(row["payload_json"]) if row["payload_json"] else None,
                    })

        # Post-check: world engine version and events must remain completely unaltered (MEM-02)
        assert world_engine.world_version == cur_version, "World engine version was mutated by memory verification!"

        return {
            "memory_id": memory.memory_id,
            "character_id": memory.character_id,
            "interpretation": memory.interpretation,
            "confidence": memory.confidence,
            "recalled_events_count": len(factual_events),
            "factual_events": factual_events,
            "factual_log_mutated": False,
        }

    def propose_evolution(
        self,
        *,
        character_id: str,
        trait: str,
        before_description: str,
        after_description: str,
        supporting_events: List[str],
        owner_influence: bool = False,
        canon_immutables_checked: bool = False,
        effective_at: Optional[str] = None,
    ) -> PersonalityEvolution:
        """Propose long-term character evolution with empirical grounding (MEM-03).

        Rejects single-prompt arbitrary overwrites.
        Requires >= 3 supporting events and verification against canon immutables.
        """
        evolution_id = "EVO-" + uuid.uuid4().hex[:10]
        eff_time = effective_at or datetime.datetime.now(datetime.timezone.utc).isoformat()

        if len(supporting_events) < 3:
            raise InvalidEvolutionError(
                f"Evolution rejected (MEM-03): Requires at least 3 supporting world events, got {len(supporting_events)}."
            )

        if not canon_immutables_checked:
            raise InvalidEvolutionError(
                "Evolution rejected (MEM-03): Proposed trait change has not been verified against owner canon immutables."
            )

        evo = PersonalityEvolution(
            evolution_id=evolution_id,
            character_id=character_id,
            effective_at=eff_time,
            trait=trait,
            before_description=before_description,
            after_description=after_description,
            supporting_events=supporting_events,
            owner_influence=owner_influence,
            status="accepted",
            canon_immutables_checked=True,
        )

        with self._lock, self.con:
            self.con.execute(
                "INSERT INTO personality_evolutions(evolution_id, character_id, effective_at, trait, "
                "before_description, after_description, supporting_events_json, owner_influence, status, canon_immutables_checked) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    evolution_id,
                    character_id,
                    eff_time,
                    trait,
                    before_description,
                    after_description,
                    json.dumps(supporting_events),
                    1 if owner_influence else 0,
                    evo.status,
                    1,
                ),
            )
        return evo

    def close(self) -> None:
        """Safely close database connection."""
        with self._lock:
            self.con.close()
