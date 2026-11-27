"""Unit and Acceptance Tests for Deterministic World Engine (WORLD-01 through WORLD-05)."""
from __future__ import annotations

import concurrent.futures
import pathlib
import tempfile
import pytest

from core.world.clock import TimeOfDay, VirtualClock
from core.world.engine import InvalidMoveError, WorldEngine
from core.world.room_graph import RoomGraph


class TestWORLD01ConcurrentMoveProposals:
    """WORLD-01: Concurrent move proposals result in exactly one valid location."""

    def test_concurrent_moves_resolve_to_single_valid_location(self):
        engine = WorldEngine(":memory:")

        # Start Ritsuka in courtyard
        engine.move_persona("01_xyn_ritsuka-orchestrator", "courtyard")
        assert engine.get_presence("01_xyn_ritsuka-orchestrator")["room_id"] == "courtyard"

        # Concurrently attempt to move Ritsuka to shared_lounge, library_archives, and game_lounge
        target_rooms = ["shared_lounge", "library_archives", "game_lounge"]

        results = []
        errors = []

        def attempt_move(room):
            try:
                ev = engine.move_persona("01_xyn_ritsuka-orchestrator", room)
                results.append(ev)
            except Exception as e:
                errors.append(e)

        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            futures = [pool.submit(attempt_move, r) for r in target_rooms]
            concurrent.futures.wait(futures)

        # Persona must be in exactly ONE room
        presence = engine.get_presence("01_xyn_ritsuka-orchestrator")
        assert presence is not None
        assert presence["room_id"] in target_rooms

        # All occupants check must reflect this single location
        for r in RoomGraph.all_room_ids():
            occupants = engine.get_room_occupants(r)
            if r == presence["room_id"]:
                assert "01_xyn_ritsuka-orchestrator" in occupants
            else:
                assert "01_xyn_ritsuka-orchestrator" not in occupants


class TestWORLD02Idempotency:
    """WORLD-02: Duplicate event/request with same idempotency_key returns identical event."""

    def test_duplicate_event_is_idempotent(self):
        engine = WorldEngine(":memory:")

        key = "idemp-test-unique-001"
        ev1 = engine.commit_event(
            actor_id="02_xyn_yukari-requirements",
            event_type="SAY",
            room_id="shared_lounge",
            idempotency_key=key,
            payload={"text": "Halo semuanya"},
        )

        initial_version = engine.world_version

        # Commit identical request with same idempotency key
        ev2 = engine.commit_event(
            actor_id="02_xyn_yukari-requirements",
            event_type="SAY",
            room_id="shared_lounge",
            idempotency_key=key,
            payload={"text": "Halo semuanya"},
        )

        assert ev1["event_id"] == ev2["event_id"]
        assert ev1["world_version"] == ev2["world_version"]
        assert engine.world_version == initial_version

        # Total events count in database remains 1
        all_events = engine.get_events()
        assert len(all_events) == 1


class TestWORLD03HeadlessExecution:
    """WORLD-03: Simulation runs fully in-process without browser dependency."""

    def test_headless_engine_runs_clock_and_rooms(self):
        engine = WorldEngine(":memory:")

        # Move multiple characters
        engine.move_persona("01_xyn_ritsuka-orchestrator", "courtyard")
        engine.move_persona("02_xyn_yukari-requirements", "shared_lounge")
        engine.move_persona("07_xyn_hibiki-frontend", "game_lounge")

        # Advance virtual clock
        t1 = engine.tick(1)
        assert t1["event_type"] == "TICK"
        assert engine.clock.current_tick == 1

        presence_ritsuka = engine.get_presence("01_xyn_ritsuka-orchestrator")
        assert presence_ritsuka["room_id"] == "courtyard"

        presence_yukari = engine.get_presence("02_xyn_yukari-requirements")
        assert presence_yukari["room_id"] == "shared_lounge"


class TestWORLD04StateRecoveryAndPersistence:
    """WORLD-04: Host restart recovers state without fabricating offline events."""

    def test_state_recovers_cleanly_from_sqlite(self):
        with tempfile.TemporaryDirectory() as td:
            db_path = str(pathlib.Path(td) / "world.db")

            # Session 1: Create world, move personas, tick clock
            engine1 = WorldEngine(db_path, start_clock="2026-11-12T08:00:00Z")
            engine1.move_persona("01_xyn_ritsuka-orchestrator", "courtyard")
            engine1.move_persona("04_xyn_miori-designer", "creative_studio")
            engine1.tick(3) # 15 minutes advanced
            v1 = engine1.world_version
            iso1 = engine1.clock.iso_time
            engine1.close()

            # Session 2: Reopen from disk (simulating restart)
            engine2 = WorldEngine(db_path)
            assert engine2.world_version == v1
            assert engine2.clock.iso_time == iso1
            assert engine2.clock.current_tick == 3

            p_ritsuka = engine2.get_presence("01_xyn_ritsuka-orchestrator")
            assert p_ritsuka["room_id"] == "courtyard"

            p_miori = engine2.get_presence("04_xyn_miori-designer")
            assert p_miori["room_id"] == "creative_studio"

            # No new fabricated events on recovery
            assert engine2.world_version == v1
            engine2.close()


class TestWORLD05ChronologicalEventOrdering:
    """WORLD-05: Committed events strictly ordered by world_version."""

    def test_events_stream_in_strict_chronological_order(self):
        engine = WorldEngine(":memory:")

        e1 = engine.commit_event(actor_id="system", event_type="INIT")
        e2 = engine.commit_event(actor_id="01_xyn_ritsuka-orchestrator", event_type="LOGIN")
        e3 = engine.move_persona("01_xyn_ritsuka-orchestrator", "courtyard")
        e4 = engine.tick(1)

        events = engine.get_events()
        assert len(events) == 4
        versions = [ev["world_version"] for ev in events]
        assert versions == [1, 2, 3, 4]
        assert events[0]["event_id"] == e1["event_id"]
        assert events[1]["event_id"] == e2["event_id"]
        assert events[2]["event_id"] == e3["event_id"]
        assert events[3]["event_id"] == e4["event_id"]
