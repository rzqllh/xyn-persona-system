"""XYN Living Academy — World Consistency & Invariant Integration Tests.

Validates:
1. 21-persona canonical dorm placement upon startup (7 Astraea, 7 Hermetica, 7 Valkyrie).
2. Suzune Xyn presence is located in Valkyrie Dormitory with status PRESENT.
3. Courtyard occupant count matches presence list.
4. Deterministic simulation step advances tick count and commits events.
5. Mission report filtering and digest labeling invariants.
"""
import pytest
from apps.academy.bridge import AcademyBridge
from core.governance.catalog import RoleCatalog
from core.routing.roster import get_profile_slug


@pytest.fixture
def fresh_bridge():
    bridge = AcademyBridge()
    yield bridge
    bridge.close()


def test_initial_presences_seed_21_personas_in_dorms(fresh_bridge):
    """Verify that all 21 personas are seeded into their 3 canonical dorms."""
    state = fresh_bridge.get_world_state()
    presences = state["presences"]
    assert len(presences) == 21, f"Expected 21 seated personas, got {len(presences)}"

    # Check 7 / 7 / 7 distribution
    astraea_count = 0
    hermetica_count = 0
    valkyrie_count = 0

    for slug, p in presences.items():
        assert p["status"] == "PRESENT"
        assert "activity" in p or "current_activity" in p
        room = p.get("room_id") or p.get("current_room")
        if room == "dorm_astraea":
            astraea_count += 1
        elif room == "dorm_hermetica":
            hermetica_count += 1
        elif room == "dorm_valkyrie":
            valkyrie_count += 1

    assert astraea_count == 7, f"Astraea expected 7 occupants, got {astraea_count}"
    assert hermetica_count == 7, f"Hermetica expected 7 occupants, got {hermetica_count}"
    assert valkyrie_count == 7, f"Valkyrie expected 7 occupants, got {valkyrie_count}"


def test_suzune_presence_consistency(fresh_bridge):
    """Verify Suzune (21) is seated in Valkyrie and not phantom-rendered in courtyard."""
    suzune_slug = get_profile_slug("xyn-21-perf")
    assert suzune_slug == "21_xyn_suzune-performance"

    state = fresh_bridge.get_world_state()
    presences = state["presences"]
    assert suzune_slug in presences

    suzune_p = presences[suzune_slug]
    assert suzune_p["room_id"] == "dorm_valkyrie"
    assert suzune_p["current_room"] == "dorm_valkyrie"
    assert suzune_p["status"] == "PRESENT"

    # Verify Courtyard is initially empty
    rooms = state["rooms"]
    assert "courtyard" in rooms
    assert suzune_slug not in rooms["courtyard"]["occupants"]
    assert len(rooms["courtyard"]["occupants"]) == 0


def test_step_world_simulation_advances_tick(fresh_bridge):
    """Verify simulation step endpoint advances clock and generates events."""
    initial_state = fresh_bridge.get_world_state()
    initial_tick = initial_state["clock"]["current_tick"]
    assert initial_tick == 0

    step_result = fresh_bridge.step_world(1)
    assert step_result["status"] == "SUCCESS"
    assert step_result["current_tick"] == 1

    # Verify events
    events = fresh_bridge.get_world_events()
    assert len(events) >= 1
    event_types = [e["event_type"] for e in events]
    assert "TICK" in event_types

    new_state = fresh_bridge.get_world_state()
    assert new_state["clock"]["current_tick"] == 1


def test_mission_reports_digest_labeling(fresh_bridge):
    """Verify mission report query excludes synthetic permanent failure fixtures."""
    reports = fresh_bridge.get_mission_reports()
    for rep in reports:
        run_id = rep.get("run_id") or ""
        assert "perm-fail" not in run_id
        if rep.get("sha256"):
            assert len(rep["sha256"]) == 64
