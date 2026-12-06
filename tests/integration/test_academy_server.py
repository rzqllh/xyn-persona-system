"""Integration test suite for Wave 5 (Visual Academy Web App) and Wave 6 (Read-Only Mission Room)."""
import json
import pytest

from apps.academy.bridge import AcademyBridge
from apps.academy.server import execute_in_process_request


@pytest.fixture
def test_bridge():
    bridge = AcademyBridge(owner_consent_active=True)
    # Transition Ritsuka via Courtyard to Shared Lounge according to room topology
    bridge.world.move_persona("01_xyn_ritsuka-orchestrator", "courtyard")
    bridge.world.move_persona("01_xyn_ritsuka-orchestrator", "shared_lounge", activity="Briefing")
    bridge.world.move_persona("02_xyn_yukari-requirements", "courtyard", activity="Walking")

    yield bridge

    bridge.close()


def test_wave_5_static_ui_served(test_bridge):
    """Wave 5: Verify static web app is served correctly."""
    status, headers, body = execute_in_process_request(test_bridge, "GET", "/")
    assert status == 200
    html = body.decode("utf-8")
    assert "XYN Living Academy" in html
    assert "campusCanvas" in html
    assert headers.get("content-type", "").startswith("text/html")


def test_wave_5_world_state_and_characters_api(test_bridge):
    """Wave 5: Verify world state, presences, and character catalog API."""
    # 1. World State
    status, headers, body = execute_in_process_request(test_bridge, "GET", "/api/world/state")
    assert status == 200
    data = json.loads(body.decode("utf-8"))
    assert "rooms" in data
    assert "clock" in data
    assert "presences" in data
    assert "shared_lounge" in data["rooms"]
    assert "01_xyn_ritsuka-orchestrator" in data["rooms"]["shared_lounge"]["occupants"]

    # 2. Characters Catalog (21 personas)
    status, headers, body = execute_in_process_request(test_bridge, "GET", "/api/characters")
    assert status == 200
    data = json.loads(body.decode("utf-8"))
    assert len(data["characters"]) == 21
    ritsuka = next(c for c in data["characters"] if c["stable_id"] == "xyn-01-xyn")
    assert ritsuka["dorm_status"] == "APPROVED_CANON"
    assert ritsuka["dorm"] == "Astraea (Sovereign)"


def test_wave_5_privacy_b_social_chat_and_blocking(test_bridge):
    """Wave 5: Verify social chat passes safe dialogue and blocks unsafe leaks."""
    # 1. Safe fictional dialogue -> Approved
    safe_payload = json.dumps({
        "speaker": "owner",
        "listener": "01_xyn_ritsuka-orchestrator",
        "room": "shared_lounge",
        "message": "Good morning Ritsuka, how are the students settling in today?"
    }).encode("utf-8")

    status, headers, body = execute_in_process_request(
        test_bridge,
        "POST",
        "/api/social/chat",
        body=safe_payload,
        headers={"Content-Type": "application/json"}
    )
    assert status == 200
    data = json.loads(body.decode("utf-8"))
    assert data["status"] == "SUCCESS"
    assert "event" in data

    # 2. Unsafe payload containing API secret -> Blocked by Privacy-B
    unsafe_payload = json.dumps({
        "speaker": "owner",
        "listener": "01_xyn_ritsuka-orchestrator",
        "room": "shared_lounge",
        "message": "Here is the key: AIzaSyB12345678901234567890123456789012"
    }).encode("utf-8")

    status_bad, headers_bad, body_bad = execute_in_process_request(
        test_bridge,
        "POST",
        "/api/social/chat",
        body=unsafe_payload,
        headers={"Content-Type": "application/json"}
    )
    assert status_bad == 403
    data_bad = json.loads(body_bad.decode("utf-8"))
    assert data_bad["status"] == "BLOCKED"


def test_academy_bridge_privacy_defaults_fail_closed(monkeypatch):
    """Default AcademyBridge must fail closed (owner_consent_active=False) and support config/env."""
    from core.privacy.transport import LiveGeminiTransport, MockGeminiTransport

    monkeypatch.delenv("XYN_ACADEMY_OWNER_CONSENT", raising=False)
    monkeypatch.delenv("XYN_ACADEMY_TRANSPORT", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    default_bridge = AcademyBridge()
    try:
        assert default_bridge.privacy.owner_consent_active is False
        assert isinstance(default_bridge.privacy.transport, MockGeminiTransport)
        blocked = default_bridge.send_social_message(
            speaker="owner",
            listener="01_xyn_ritsuka-orchestrator",
            room="shared_lounge",
            message="Good morning Ritsuka!",
        )
        assert blocked["status"] == "BLOCKED"
        assert blocked["category"] == "CONSENT_REVOKED"
        assert blocked["outbound_called"] is False
    finally:
        default_bridge.close()

    live_no_consent = AcademyBridge(owner_consent_active=False, transport_mode="live")
    try:
        assert isinstance(live_no_consent.privacy.transport, LiveGeminiTransport)
        blocked_live = live_no_consent.send_social_message(
            speaker="owner",
            listener="01_xyn_ritsuka-orchestrator",
            room="shared_lounge",
            message="Good morning Ritsuka!",
        )
        assert blocked_live["status"] == "BLOCKED"
        assert blocked_live["category"] == "CONSENT_REVOKED"
        assert blocked_live["outbound_called"] is False
    finally:
        live_no_consent.close()

    live_no_key = AcademyBridge(owner_consent_active=True, transport_mode="live")
    try:
        assert isinstance(live_no_key.privacy.transport, LiveGeminiTransport)
        res = live_no_key.send_social_message(
            speaker="owner",
            listener="01_xyn_ritsuka-orchestrator",
            room="shared_lounge",
            message="Good morning Ritsuka!",
        )
        assert res["status"] == "ERROR"
        assert "CREDENTIAL NOT AVAILABLE" in res["reason"]
    finally:
        live_no_key.close()

    monkeypatch.setenv("XYN_ACADEMY_OWNER_CONSENT", "true")
    monkeypatch.setenv("XYN_ACADEMY_TRANSPORT", "mock")
    env_bridge = AcademyBridge()
    try:
        assert env_bridge.privacy.owner_consent_active is True
        ok = env_bridge.send_social_message(
            speaker="owner",
            listener="01_xyn_ritsuka-orchestrator",
            room="shared_lounge",
            message="Good morning Ritsuka!",
        )
        assert ok["status"] == "SUCCESS"
    finally:
        env_bridge.close()

    with pytest.raises(ValueError, match="Unsupported academy transport mode"):
        AcademyBridge(transport_mode="invalid")


def test_wave_6_mission_room_read_only_boundary(test_bridge):
    """Wave 6: Mission Room is strictly read-only; mutation/dispatch endpoints are rejected."""
    # 1. Read tasks
    status, _, body = execute_in_process_request(test_bridge, "GET", "/api/mission/tasks")
    assert status == 200
    data = json.loads(body.decode("utf-8"))
    assert data["read_only"] is True
    assert data["dispatch_privilege"] == "DISALLOWED"

    # 2. Read reports
    status, _, body = execute_in_process_request(test_bridge, "GET", "/api/mission/reports")
    assert status == 200
    data = json.loads(body.decode("utf-8"))
    assert data["read_only"] is True

    # 3. Attempting to POST to mission tasks -> 405 Method Not Allowed
    post_payload = json.dumps({"action": "dispatch_task", "objective": "deploy"}).encode("utf-8")
    status_post, _, body_post = execute_in_process_request(
        test_bridge,
        "POST",
        "/api/mission/tasks",
        body=post_payload,
        headers={"Content-Type": "application/json"}
    )
    assert status_post == 405
    data_post = json.loads(body_post.decode("utf-8"))
    assert "strictly read-only" in data_post["message"]
