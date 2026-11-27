"""Unit test suite for Social Intelligence & Subjective Memory (SOC-01..03, MEM-01..03)."""
import pytest

from core.memory.models import SubjectiveMemory
from core.memory.store import (
    InvalidEvolutionError,
    MemoryAccessDeniedError,
    MemoryStore,
)
from core.social.intent_engine import IntentEngine
from core.social.models import (
    RelationshipGraph,
    SocialAction,
)
from core.world.engine import WorldEngine


def test_soc_01_invitation_handling_affinity_and_quiet_period():
    """SOC-01: Test invitation resolution (accept, decline, postpone)."""
    graph = RelationshipGraph()
    engine = IntentEngine(relationship_graph=graph)

    # 1. High affinity during day -> Accept (Move/Join)
    graph.record_interaction("04_xyn_miori-designer", "01_xyn_ritsuka-orchestrator", "Helped with UI design", affinity_delta=0.4)
    intent = engine.handle_invitation(
        invitee_id="04_xyn_miori-designer",
        inviter_id="01_xyn_ritsuka-orchestrator",
        room_id="creative_studio",
        activity="Sketching",
        current_activity="Reading",
        is_quiet_hours=False,
        world_version=10,
    )
    assert intent.action in (SocialAction.MOVE, SocialAction.JOIN_GROUP)
    assert intent.actor_id == "04_xyn_miori-designer"
    assert "favorable" in intent.reason_summary.lower()

    # 2. Quiet hours -> Decline
    intent_quiet = engine.handle_invitation(
        invitee_id="04_xyn_miori-designer",
        inviter_id="01_xyn_ritsuka-orchestrator",
        room_id="creative_studio",
        activity="Sketching",
        current_activity="Resting",
        is_quiet_hours=True,
        world_version=11,
    )
    assert intent_quiet.action == SocialAction.DECLINE
    assert "quiet hours" in intent_quiet.reason_summary.lower()

    # 3. Busy with deep focus during day -> Postpone
    intent_busy = engine.handle_invitation(
        invitee_id="04_xyn_miori-designer",
        inviter_id="01_xyn_ritsuka-orchestrator",
        room_id="creative_studio",
        activity="Sketching",
        current_activity="Deep Focus",
        is_quiet_hours=False,
        world_version=12,
    )
    assert intent_busy.action == SocialAction.POSTPONE
    assert "postponing" in intent_busy.reason_summary.lower()


def test_soc_02_quiet_hours_resting():
    """SOC-02: Agents resting peacefully during quiet hours without forced dialogue."""
    engine = IntentEngine()

    intent = engine.evaluate_tick_intent(
        actor_id="02_xyn_yukari-requirements",
        current_room="dorm_astraea",
        is_quiet_hours=True,
        world_version=50,
    )
    assert intent.action == SocialAction.REST
    assert "resting peacefully" in intent.reason_summary.lower()


def test_soc_03_asymmetric_relationships():
    """SOC-03: Asymmetric relationship graph where A->B is independent of B->A."""
    graph = RelationshipGraph()

    # Ritsuka admires Yukari's analytical precision
    graph.record_interaction("01_xyn_ritsuka-orchestrator", "02_xyn_yukari-requirements", "Deeply impressed by analysis", affinity_delta=0.6)

    edge_a = graph.get_relationship("01_xyn_ritsuka-orchestrator", "02_xyn_yukari-requirements")
    edge_b = graph.get_relationship("02_xyn_yukari-requirements", "01_xyn_ritsuka-orchestrator")

    assert edge_a.affinity > 0.5
    assert edge_b.affinity == 0.0  # Asymmetry preserved!
    assert edge_a.interaction_count == 1
    assert edge_b.interaction_count == 0


def test_mem_01_private_cognitive_boundary():
    """MEM-01: Private self memories cannot be read by another persona."""
    store = MemoryStore()
    try:
        # Ritsuka records private cognitive reflection
        mem_priv = store.record_memory(
            character_id="01_xyn_ritsuka-orchestrator",
            recalled_event_ids=["EVT-001"],
            interpretation="I felt slightly overwhelmed during the morning briefing.",
            visibility="private_self",
        )

        # Ritsuka records shared reflection
        mem_pub = store.record_memory(
            character_id="01_xyn_ritsuka-orchestrator",
            recalled_event_ids=["EVT-002"],
            interpretation="The courtyard garden looks peaceful this morning.",
            visibility="shared_to_group",
        )

        # 1. Ritsuka querying own memories -> sees both
        own_mems = store.get_character_memories("01_xyn_ritsuka-orchestrator", caller_id="01_xyn_ritsuka-orchestrator")
        assert len(own_mems) == 2

        # 2. Yukari querying Ritsuka's memories -> sees ONLY shared_to_group
        yukari_view = store.get_character_memories("01_xyn_ritsuka-orchestrator", caller_id="02_xyn_yukari-requirements")
        assert len(yukari_view) == 1
        assert yukari_view[0].memory_id == mem_pub.memory_id

        # 3. Yukari attempting to query private memory by ID -> raises MemoryAccessDeniedError
        with pytest.raises(MemoryAccessDeniedError):
            store.get_memory(mem_priv.memory_id, caller_id="02_xyn_yukari-requirements")

    finally:
        store.close()


def test_mem_02_subjective_memory_preserves_factual_event_log():
    """MEM-02: Subjective imperfect memory does NOT rewrite factual world events."""
    world = WorldEngine()
    store = MemoryStore()

    try:
        # Move Ritsuka to courtyard
        evt = world.move_persona("01_xyn_ritsuka-orchestrator", "courtyard", activity="Walking")
        event_id = evt["event_id"]
        version_before = world.world_version

        # Ritsuka records an exaggerated / imperfect subjective memory of the walk
        mem = store.record_memory(
            character_id="01_xyn_ritsuka-orchestrator",
            recalled_event_ids=[event_id],
            interpretation="A sudden massive gust of wind blew my coat away in the courtyard!",
            confidence=0.6,
        )

        # Verify memory vs factual event log
        report = store.verify_memory_vs_event(mem, world)

        assert report["factual_log_mutated"] is False
        assert report["recalled_events_count"] == 1
        assert report["factual_events"][0]["payload"]["to_room"] == "courtyard"

        # Factual world version must remain identical
        assert world.world_version == version_before

    finally:
        world.close()
        store.close()


def test_mem_03_guided_evolution_requires_empirical_backing():
    """MEM-03: Personality evolution rejects single-prompt arbitrary overwrites."""
    store = MemoryStore()

    try:
        # 1. Rejection: Less than 3 supporting events
        with pytest.raises(InvalidEvolutionError, match="Requires at least 3 supporting"):
            store.propose_evolution(
                character_id="07_xyn_hibiki-frontend",
                trait="patience",
                before_description="Easily irritated by slow feedback.",
                after_description="Patiently mentors peers during debugging.",
                supporting_events=["EVT-1", "EVT-2"],  # Only 2 events!
                canon_immutables_checked=True,
            )

        # 2. Rejection: Canon immutables not verified
        with pytest.raises(InvalidEvolutionError, match="not been verified against owner canon immutables"):
            store.propose_evolution(
                character_id="07_xyn_hibiki-frontend",
                trait="patience",
                before_description="Easily irritated by slow feedback.",
                after_description="Patiently mentors peers during debugging.",
                supporting_events=["EVT-1", "EVT-2", "EVT-3"],
                canon_immutables_checked=False,  # Unverified!
            )

        # 3. Acceptance: >= 3 supporting events AND verified against canon immutables
        evo = store.propose_evolution(
            character_id="07_xyn_hibiki-frontend",
            trait="patience",
            before_description="Easily irritated by slow feedback.",
            after_description="Patiently mentors peers during debugging.",
            supporting_events=["EVT-101", "EVT-102", "EVT-103", "EVT-104"],
            canon_immutables_checked=True,
        )

        assert evo.status == "accepted"
        assert len(evo.supporting_events) == 4
        assert evo.canon_immutables_checked is True

    finally:
        store.close()
