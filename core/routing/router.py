"""Ritsuka Xyn Controller Routing Engine.

Provides deterministic prompt generation, JSON response parsing, bounded retry,
and domain validation according to XYN governance rules.
"""
from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Optional, Tuple

from .roster import (
    CONTROLLER,
    ID_TO_HANDLE,
    ID_TO_SLUG,
    RITSUKA_CONTEXT,
    ROSTER,
    normalize_profile_id,
)


class RoutingError(RuntimeError):
    """Raised when routing fails or cannot be resolved."""
    pass


def build_routing_prompt(task: str, *, portable: bool = False) -> str:
    """Build the initial controller routing prompt for Ritsuka."""
    roster_lines = "\n".join(
        f"- {ID_TO_HANDLE[profile] if portable else ID_TO_SLUG[profile]}: {role}"
        for profile, role in ROSTER.items()
    )
    profile_example = "first-name" if portable else "xyn-XX-yyy"
    return (
        f"{RITSUKA_CONTEXT}\n\n"
        "You are Ritsuka Xyn, main controller of the XYN persona system.\n"
        "Given the user task below, select 1 lead specialist and up to 2 supporting specialists.\n"
        "If this is casual chat or simple inquiry requiring no specialists, set lead to null.\n\n"
        f"Available Specialists:\n{roster_lines}\n\n"
        f"User Task: {task}\n\n"
        "Return ONLY a valid JSON object with this exact schema:\n"
        "{\n"
        f'  "lead": "{profile_example}" or null,\n'
        f'  "support": ["{profile_example}"],\n'
        '  "reasoning": "brief explanation in Indonesian/English"\n'
        "}\n"
        "Do not wrap in additional commentary outside the JSON block."
    )


def build_routing_repair_prompt(task: str, raw_output: str) -> str:
    """Build a strict retry prompt when previous routing output failed JSON parsing."""
    return (
        f"{RITSUKA_CONTEXT}\n\n"
        "Your previous output was NOT valid JSON.\n"
        "Output ONLY raw JSON with keys 'lead', 'support', 'reasoning'. "
        "No Markdown fences, no explanation, no headers.\n\n"
        f"Task: {task}\n"
        f"Previous output snippet: {raw_output[:200]}"
    )


def extract_json_block(text: str) -> Optional[Dict[str, Any]]:
    """Extract and parse a JSON block from arbitrary model text."""
    text = text.strip()
    if not text:
        return None

    # 1. Direct parse attempt
    try:
        obj = json.loads(text)
        if isinstance(obj, dict):
            return obj
    except ValueError:
        pass

    # 2. Markdown fenced block
    fence_match = re.search(r"```(?:json)?\s*(\{[\s\S]*?\})\s*```", text, re.IGNORECASE)
    if fence_match:
        try:
            obj = json.loads(fence_match.group(1))
            if isinstance(obj, dict):
                return obj
        except ValueError:
            pass

    # 3. Outer bracket search
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            obj = json.loads(text[start : end + 1])
            if isinstance(obj, dict):
                return obj
        except ValueError:
            pass

    return None


def validate_routing_plan(plan: Dict[str, Any]) -> Tuple[Optional[str], List[str], str]:
    """Validate routing plan structure and profiles against allowlist.
    
    Returns:
        (lead_profile, list_of_support_profiles, reasoning)
    Raises:
        RoutingError on invalid schema or unauthorized profiles.
    """
    lead = plan.get("lead")
    support = plan.get("support", [])
    reasoning = str(plan.get("reasoning", "")).strip()

    lead_id = normalize_profile_id(lead)
    if lead is not None:
        if lead_id in (None, CONTROLLER):
            raise RoutingError(f"Unauthorized or unknown lead profile: {lead}")

    if not isinstance(support, list):
        support = []

    valid_support: List[str] = []
    seen = {lead_id}
    for s in support:
        if not isinstance(s, str):
            continue
        support_id = normalize_profile_id(s)
        if support_id in (None, CONTROLLER):
            raise RoutingError(f"Unauthorized or unknown support profile: {s}")
        if support_id not in seen:
            valid_support.append(s)
            seen.add(support_id)

    # Invariant: Lead + at most two support specialists per dispatch group
    if len(valid_support) > 2:
        valid_support = valid_support[:2]

    return lead, valid_support, reasoning
