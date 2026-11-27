"""Regression test: non-JSON controller routing triggers bounded repair retry."""
from __future__ import annotations

from core.routing.router import (
    build_routing_repair_prompt,
    extract_json_block,
    validate_routing_plan,
)


def test_routing_non_json_triggers_repair_flow():
    # Model conversational non-JSON failure
    malformed_output = (
        "Halo! Menurut saya, tugas riset ini sebaiknya dikerjakan oleh Fuyuka (03_xyn_fuyuka-researcher), "
        "karena dia ahli dalam evaluasi sumber data."
    )
    assert extract_json_block(malformed_output) is None

    # Repair prompt is constructed
    repair_prompt = build_routing_repair_prompt("Bandingkan survei A dan B", malformed_output)
    assert "Your previous output was NOT valid JSON" in repair_prompt
    assert "Output ONLY raw JSON" in repair_prompt

    # Model repair output
    repaired_output = (
        '{"lead": "03_xyn_fuyuka-researcher", "support": [], "reasoning": "Fuyuka research"}'
    )
    plan = extract_json_block(repaired_output)
    assert plan is not None

    lead, support, r = validate_routing_plan(plan)
    assert lead == "03_xyn_fuyuka-researcher"
    assert support == []
