"""XYN Living Academy Deterministic World Engine.

Manages the headless virtual world simulation, room presence graph,
concurrency mutex, idempotent event log, and crash recovery.
"""
from __future__ import annotations

import json
import sqlite3
import threading
import uuid
from typing import Any, Dict, List, Optional, Tuple

from .clock import VirtualClock
from .room_graph import RoomGraph


class WorldEngineError(Exception):
    pass


class InvalidMoveError(WorldEngineError):
    pass


class DuplicateEventError(WorldEngineError):
    pass


class WorldEngine:
    """Deterministic, headless SQLite-backed world engine."""

    SCHEMA = """
    CREATE TABLE IF NOT EXISTS world_state (
        key TEXT PRIMARY KEY,
        value TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS world_events (
        event_id TEXT PRIMARY KEY,
        world_version INTEGER NOT NULL,
        occurred_at TEXT NOT NULL,
        actor_id TEXT NOT NULL,
        event_type TEXT NOT NULL,
        room_id TEXT,
        channel_id TEXT,
        visibility TEXT NOT NULL,
        source TEXT NOT NULL,
        participants_json TEXT NOT NULL,
        causal_json TEXT,
        idempotency_key TEXT UNIQUE,
        payload_json TEXT,
        committed INTEGER NOT NULL DEFAULT 1
    );

    CREATE INDEX IF NOT EXISTS idx_events_version ON world_events(world_version);
    CREATE INDEX IF NOT EXISTS idx_events_room ON world_events(room_id);
    CREATE INDEX IF NOT EXISTS idx_events_idempotency ON world_events(idempotency_key);

    CREATE TABLE IF NOT EXISTS persona_presence (
        persona_id TEXT PRIMARY KEY,
        room_id TEXT NOT NULL,
        status TEXT NOT NULL,
        current_activity TEXT NOT NULL,
        last_moved_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );
    """

    def __init__(self, db_path: str = ":memory:", *, start_clock: str = "2026-11-12T08:00:00Z"):
        self.db_path = db_path
        self.con = sqlite3.connect(db_path, check_same_thread=False)
        self.con.row_factory = sqlite3.Row
        self._lock = threading.RLock()
        self.clock = VirtualClock(start_time=start_clock)
        self.world_version = 0

        self._init_db()
        self.recover_state()

    def _init_db(self) -> None:
        with self._lock, self.con:
            self.con.executescript(self.SCHEMA)

    def recover_state(self) -> None:
        """Recover world version, clock, and presence from committed database state."""
        with self._lock:
            # 1. Recover world_version
            cur = self.con.execute("SELECT MAX(world_version) FROM world_events")
            row = cur.fetchone()
            if row and row[0] is not None:
                self.world_version = int(row[0])
            else:
                self.world_version = 0

            # 2. Recover clock state
            cur = self.con.execute("SELECT value FROM world_state WHERE key='virtual_clock'")
            clock_row = cur.fetchone()
            if clock_row:
                clock_data = json.loads(clock_row[0])
                self.clock = VirtualClock.from_state(clock_data)

    def _save_clock_state(self) -> None:
        state_json = json.dumps(self.clock.to_state())
        self.con.execute(
            "INSERT INTO world_state(key, value) VALUES('virtual_clock', ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (state_json,),
        )

    def commit_event(
        self,
        *,
        actor_id: str,
        event_type: str,
        visibility: str = "public",
        source: str = "deterministic_engine",
        participants: Optional[List[str]] = None,
        room_id: Optional[str] = None,
        channel_id: Optional[str] = None,
        causal_event_ids: Optional[List[str]] = None,
        idempotency_key: Optional[str] = None,
        payload: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Atomically commit a validated world event adhering to world_event.schema.json."""
        with self._lock:
            # Check idempotency (WORLD-02)
            if idempotency_key:
                cur = self.con.execute(
                    "SELECT event_id, world_version, occurred_at, actor_id, event_type, "
                    "room_id, channel_id, visibility, source, participants_json, "
                    "causal_json, idempotency_key, payload_json, committed "
                    "FROM world_events WHERE idempotency_key=?",
                    (idempotency_key,),
                )
                existing = cur.fetchone()
                if existing:
                    # Return existing committed event without duplicating state mutation
                    return {
                        "event_id": existing["event_id"],
                        "world_version": existing["world_version"],
                        "occurred_at": existing["occurred_at"],
                        "actor_id": existing["actor_id"],
                        "event_type": existing["event_type"],
                        "room_id": existing["room_id"],
                        "channel_id": existing["channel_id"],
                        "visibility": existing["visibility"],
                        "source": existing["source"],
                        "participants": json.loads(existing["participants_json"]),
                        "causal_event_ids": json.loads(existing["causal_json"]) if existing["causal_json"] else [],
                        "idempotency_key": existing["idempotency_key"],
                        "payload": json.loads(existing["payload_json"]) if existing["payload_json"] else None,
                        "committed": bool(existing["committed"]),
                    }

            self.world_version += 1
            event_id = "EVT-" + uuid.uuid4().hex[:12]
            occurred_at = self.clock.iso_time
            parts = participants or ([actor_id] if actor_id else [])
            parts_json = json.dumps(list(set(parts)))
            causal_json = json.dumps(causal_event_ids or [])
            payload_json = json.dumps(payload) if payload else None

            with self.con:
                self.con.execute(
                    "INSERT INTO world_events(event_id, world_version, occurred_at, actor_id, "
                    "event_type, room_id, channel_id, visibility, source, participants_json, "
                    "causal_json, idempotency_key, payload_json, committed) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)",
                    (
                        event_id,
                        self.world_version,
                        occurred_at,
                        actor_id,
                        event_type,
                        room_id,
                        channel_id,
                        visibility,
                        source,
                        parts_json,
                        causal_json,
                        idempotency_key,
                        payload_json,
                    ),
                )

            return {
                "event_id": event_id,
                "world_version": self.world_version,
                "occurred_at": occurred_at,
                "actor_id": actor_id,
                "event_type": event_type,
                "room_id": room_id,
                "channel_id": channel_id,
                "visibility": visibility,
                "source": source,
                "participants": parts,
                "causal_event_ids": causal_event_ids or [],
                "idempotency_key": idempotency_key,
                "payload": payload,
                "committed": True,
            }

    def move_persona(
        self,
        persona_id: str,
        to_room: str,
        *,
        activity: str = "Idle",
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Atomically transition a persona to another room (WORLD-01)."""
        if not RoomGraph.is_valid_room(to_room):
            raise InvalidMoveError(f"Target room '{to_room}' does not exist in academy room graph")

        with self._lock:
            # Check current presence
            cur = self.con.execute("SELECT room_id FROM persona_presence WHERE persona_id=?", (persona_id,))
            row = cur.fetchone()
            from_room = row[0] if row else None

            if from_room and not RoomGraph.can_transition(from_room, to_room):
                raise InvalidMoveError(f"Cannot transition directly from '{from_room}' to '{to_room}'")

            now = self.clock.iso_time

            # Update presence atomically inside transaction
            with self.con:
                self.con.execute(
                    "INSERT INTO persona_presence(persona_id, room_id, status, current_activity, last_moved_at, updated_at) "
                    "VALUES (?, ?, 'PRESENT', ?, ?, ?) "
                    "ON CONFLICT(persona_id) DO UPDATE SET "
                    "room_id=excluded.room_id, status='PRESENT', current_activity=excluded.current_activity, "
                    "last_moved_at=excluded.last_moved_at, updated_at=excluded.updated_at",
                    (persona_id, to_room, activity, now, now),
                )

            # Emit atomic movement event
            event = self.commit_event(
                actor_id=persona_id,
                event_type="MOVE",
                room_id=to_room,
                visibility="public",
                source="deterministic_engine",
                participants=[persona_id],
                idempotency_key=idempotency_key,
                payload={"from_room": from_room, "to_room": to_room, "activity": activity},
            )
            return event

    def get_presence(self, persona_id: str) -> Optional[Dict[str, Any]]:
        """Return the current verified room and activity of a persona."""
        with self._lock:
            cur = self.con.execute(
                "SELECT persona_id, room_id, status, current_activity, last_moved_at, updated_at "
                "FROM persona_presence WHERE persona_id=?",
                (persona_id,),
            )
            row = cur.fetchone()
            if not row:
                return None
            return {
                "persona_id": row["persona_id"],
                "room_id": row["room_id"],
                "status": row["status"],
                "current_activity": row["current_activity"],
                "last_moved_at": row["last_moved_at"],
                "updated_at": row["updated_at"],
            }

    def get_room_occupants(self, room_id: str) -> List[str]:
        """Return all personas currently present in a room."""
        with self._lock:
            cur = self.con.execute(
                "SELECT persona_id FROM persona_presence WHERE room_id=? AND status='PRESENT'",
                (room_id,),
            )
            return [r[0] for r in cur.fetchall()]

    def tick(self, steps: int = 1) -> Dict[str, Any]:
        """Advance world clock and emit virtual TICK event."""
        with self._lock:
            self.clock.tick(steps)
            with self.con:
                self._save_clock_state()

            event = self.commit_event(
                actor_id="system",
                event_type="TICK",
                visibility="public",
                source="deterministic_engine",
                payload={
                    "current_tick": self.clock.current_tick,
                    "time_of_day": self.clock.time_of_day,
                    "iso_time": self.clock.iso_time,
                },
            )
            return event

    def get_events(
        self,
        *,
        since_version: int = 0,
        room_id: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Return committed world events in strict chronological version order (WORLD-05)."""
        with self._lock:
            query = "SELECT * FROM world_events WHERE world_version > ?"
            params: List[Any] = [since_version]
            if room_id:
                query += " AND (room_id=? OR room_id IS NULL)"
                params.append(room_id)
            query += " ORDER BY world_version ASC LIMIT ?"
            params.append(limit)

            cur = self.con.execute(query, params)
            events = []
            for row in cur.fetchall():
                events.append({
                    "event_id": row["event_id"],
                    "world_version": row["world_version"],
                    "occurred_at": row["occurred_at"],
                    "actor_id": row["actor_id"],
                    "event_type": row["event_type"],
                    "room_id": row["room_id"],
                    "channel_id": row["channel_id"],
                    "visibility": row["visibility"],
                    "source": row["source"],
                    "participants": json.loads(row["participants_json"]),
                    "causal_event_ids": json.loads(row["causal_json"]) if row["causal_json"] else [],
                    "idempotency_key": row["idempotency_key"],
                    "payload": json.loads(row["payload_json"]) if row["payload_json"] else None,
                    "committed": bool(row["committed"]),
                })
            return events

    def close(self) -> None:
        """Safely close database connections."""
        with self._lock:
            self.con.close()
