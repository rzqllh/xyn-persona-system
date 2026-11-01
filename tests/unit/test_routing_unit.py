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
    assert is_valid_profile("xyn-03-res")
    assert is_valid_profile("xyn-13-test")
    assert not is_valid_profile("xyn-99-unknown")
    assert not is_valid_profile("hacker")


def test_build_routing_prompt_includes_context_and_roster():
    prompt = build_routing_prompt("Bandingkan survei A dan B")
    assert "Ritsuka Xyn" in prompt
    assert "xyn-03-res" in prompt
    assert "lead" in prompt
    assert "support" in prompt


def test_extract_json_block_variations():
    # Direct JSON
    assert extract_json_block('{"lead": "xyn-03-res", "support": []}') == {
        "lead": "xyn-03-res",
        "support": [],
    }

    # Markdown fenced JSON
    fenced = """Berikut rekomendasinya:
```json
{
  "lead": "xyn-05-be",
  "support": ["xyn-08-db"],
  "reasoning": "backend with database support"
}
```
Semoga membantu."""
    res = extract_json_block(fenced)
    assert res is not None
    assert res["lead"] == "xyn-05-be"
    assert res["support"] == ["xyn-08-db"]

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
        "lead": "xyn-03-res",
        "support": ["xyn-18-ctx", "xyn-02-req"],
        "reasoning": "Research needed",
    }
    lead, support, r = validate_routing_plan(plan)
    assert lead == "xyn-03-res"
    assert support == ["xyn-18-ctx", "xyn-02-req"]

    # Maximum 2 support specialists enforced
    plan_too_many = {
        "lead": "xyn-05-be",
        "support": ["xyn-06-api", "xyn-08-db", "xyn-10-devops"],
        "reasoning": "Too many",
    }
    lead, support, r = validate_routing_plan(plan_too_many)
    assert len(support) == 2
    assert support == ["xyn-06-api", "xyn-08-db"]

    # Unknown profile raises RoutingError
    with pytest.raises(RoutingError, match="Unauthorized or unknown"):
        validate_routing_plan({"lead": "xyn-evil-ai", "support": []})

    with pytest.raises(RoutingError, match="Unauthorized or unknown"):
        validate_routing_plan({"lead": "xyn-05-be", "support": ["xyn-fake"]})
