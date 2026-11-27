"""Integration tests for durable social persistence and runtime scheduler."""
import time
from pathlib import Path

from core.memory.store import MemoryStore
from core.simulation.scheduler import SocialScheduler
from core.social.models import RelationshipGraph
from core.world.engine import WorldEngine


def test_relationship_graph_durable_sqlite_persistence(tmp_path: Path):
    """Verify that RelationshipGraph persists edges to SQLite and completely restores them across restarts."""
    db_file = str(tmp_path / "social_persistence.db")

    # Session 1: Accumulate relationships
    g1 = RelationshipGraph(db_file)
    g1.record_interaction(
        "01_xyn_ritsuka-orchestrator",
        "02_xyn_yukari-requirements",
        "Strategic morning dialogue",
        affinity_delta=0.45,
        trust_delta=0.25,
    )
    g1.record_interaction(
        "02_xyn_yukari-requirements",
        "01_xyn_ritsuka-orchestrator",
        "Reviewed requirements brief",
        affinity_delta=0.15,
        trust_delta=0.10,
    )
    g1.record_interaction(
        "04_xyn_miori-designer",
        "07_xyn_hibiki-frontend",
        "Shared UI tokens",
        affinity_delta=0.30,
        trust_delta=0.20,
    )

    edge_r_to_y_1 = g1.get_relationship("01_xyn_ritsuka-orchestrator", "02_xyn_yukari-requirements")
    assert round(edge_r_to_y_1.affinity, 2) == 0.45
    assert edge_r_to_y_1.interaction_count == 1
    assert len(edge_r_to_y_1.causal_history) == 1
    g1.close()

    # Session 2: Fresh instance pointing to the same SQLite database
    g2 = RelationshipGraph(db_file)
    edge_r_to_y_2 = g2.get_relationship("01_xyn_ritsuka-orchestrator", "02_xyn_yukari-requirements")
    edge_y_to_r_2 = g2.get_relationship("02_xyn_yukari-requirements", "01_xyn_ritsuka-orchestrator")
    edge_m_to_h_2 = g2.get_relationship("04_xyn_miori-designer", "07_xyn_hibiki-frontend")

    # Verify complete restoration of asymmetric edges
    assert round(edge_r_to_y_2.affinity, 2) == 0.45
    assert round(edge_r_to_y_2.trust, 2) == 0.75  # default 0.5 + 0.25
    assert edge_r_to_y_2.interaction_count == 1
    assert "Strategic morning dialogue" in edge_r_to_y_2.causal_history[0]

    assert round(edge_y_to_r_2.affinity, 2) == 0.15
    assert round(edge_y_to_r_2.trust, 2) == 0.60  # default 0.5 + 0.10
    assert edge_y_to_r_2.interaction_count == 1

    assert round(edge_m_to_h_2.affinity, 2) == 0.30
    assert edge_m_to_h_2.interaction_count == 1

    # Further interaction in session 2 accumulates cleanly
    g2.record_interaction(
        "01_xyn_ritsuka-orchestrator",
        "02_xyn_yukari-requirements",
        "Afternoon check-in",
        affinity_delta=0.10,
    )
    assert round(edge_r_to_y_2.affinity, 2) == 0.55
    assert edge_r_to_y_2.interaction_count == 2
    assert len(edge_r_to_y_2.causal_history) == 2
    g2.close()


def test_social_scheduler_tick_and_pause_semantics():
    """Verify that SocialScheduler advances time deterministically and pauses cleanly."""
    world = WorldEngine()
    world.move_persona("01_xyn_ritsuka-orchestrator", "shared_lounge", activity="Planning")
    world.move_persona("04_xyn_miori-designer", "creative_studio", activity="Drafting")

    scheduler = SocialScheduler(world, tick_interval_sec=0.05)

    try:
        # Step 1: Step manually
        res1 = scheduler.step_simulation()
        assert res1["current_tick"] == 1
        assert res1["actions_count"] == 2

        # Step 2: Background run and stop
        scheduler.start()
        time.sleep(0.15)
        scheduler.stop()

        # World must be paused
        assert scheduler.is_running is False
        tick_after_stop = world.clock.current_tick

        time.sleep(0.1)
        # Ensure zero fabricated ticks occurred while host stopped
        assert world.clock.current_tick == tick_after_stop

    finally:
        world.close()
