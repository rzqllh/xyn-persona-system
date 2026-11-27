"""Unit tests for Ritsuka routing engine, prompt generation, and JSON parsing."""
from __future__ import annotations

import pytest
from core.routing.roster import CONTROLLER, ROSTER, is_valid_profile
from core.routing.router import (
    RoutingError,
    build_routing_prompt,
    build_routing_repair_prompt,
    extract_json_block,
    validate_routing_plan,
)


def test_is_valid_profile():
    assert is_valid_profile(CONTROLLER)
    assert is_valid_profile("03_xyn_fuyuka-researcher")
    assert is_valid_profile("13_xyn_rinne-tester")
    assert not is_valid_profile("xyn-99-unknown")
    assert not is_valid_profile("hacker")


def test_build_routing_prompt_includes_context_and_roster():
    prompt = build_routing_prompt("Bandingkan survei A dan B")
    assert "Ritsuka Xyn" in prompt
    assert "03_xyn_fuyuka-researcher" in prompt
    assert "lead" in prompt
    assert "support" in prompt


def test_extract_json_block_variations():
    # Direct JSON
    assert extract_json_block('{"lead": "03_xyn_fuyuka-researcher", "support": []}') == {
        "lead": "03_xyn_fuyuka-researcher",
        "support": [],
    }

    # Markdown fenced JSON
    fenced = """Berikut rekomendasinya:
```json
{
  "lead": "05_xyn_kanade-backend",
  "support": ["08_xyn_tamaki-database"],
  "reasoning": "backend with database support"
}
```
Semoga membantu."""
    res = extract_json_block(fenced)
    assert res is not None
    assert res["lead"] == "05_xyn_kanade-backend"
    assert res["support"] == ["08_xyn_tamaki-database"]

    # Embedded in conversational prose
    prose = 'Oke, ini alurnya: {"lead": null, "support": [], "reasoning": "casual chat"} makasih.'
    res = extract_json_block(prose)
    assert res is not None
    assert res["lead"] is None

    # Completely non-JSON returns None
    assert extract_json_block("Halo Ritsuka di sini, tidak ada JSON!") is None


def test_validate_routing_plan():
    # Valid lead + support
    plan = {
        "lead": "03_xyn_fuyuka-researcher",
        "support": ["18_xyn_yuzuki-context", "02_xyn_yukari-requirements"],
        "reasoning": "Research needed",
    }
    lead, support, r = validate_routing_plan(plan)
    assert lead == "03_xyn_fuyuka-researcher"
    assert support == ["18_xyn_yuzuki-context", "02_xyn_yukari-requirements"]

    # Maximum 2 support specialists enforced
    plan_too_many = {
        "lead": "05_xyn_kanade-backend",
        "support": ["06_xyn_kotone-api", "08_xyn_tamaki-database", "10_xyn_ritsuko-devops"],
        "reasoning": "Too many",
    }
    lead, support, r = validate_routing_plan(plan_too_many)
    assert len(support) == 2
    assert support == ["06_xyn_kotone-api", "08_xyn_tamaki-database"]

    # Unknown profile raises RoutingError
    with pytest.raises(RoutingError, match="Unauthorized or unknown"):
        validate_routing_plan({"lead": "xyn-evil-ai", "support": []})

    with pytest.raises(RoutingError, match="Unauthorized or unknown"):
        validate_routing_plan({"lead": "05_xyn_kanade-backend", "support": ["xyn-fake"]})
