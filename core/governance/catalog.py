"""XYN Persona Role Catalog and Capabilities."""
from __future__ import annotations

from typing import Dict, List, Set

from ..routing.roster import (
    CONTROLLER,
    ID_TO_SLUG,
    QA_AUDITOR,
    QA_PRIMARY,
    ROSTER,
    normalize_profile_id,
)

CORE_ROLES = (
    "xyn", "req", "res", "des", "be", "api", "fe", "db", "ai",
    "devops", "int", "dbg", "test", "aud", "sec", "rel", "doc", "ctx"
)
OPTIONAL_ROLES = ("clean", "mob", "perf")
ALL_ROLES = CORE_ROLES + OPTIONAL_ROLES


class RoleCatalog:
    """The 18 core roles (including xyn) plus 3 optional roles."""

    @staticmethod
    def get_role_description(code: str) -> str:
        stable_id = normalize_profile_id(code)
        if stable_id == CONTROLLER:
            return "Ritsuka - Main Orchestrator and Controller"
        if stable_id and stable_id in ROSTER:
            return ROSTER[stable_id]
        return "Unknown role"

    @staticmethod
    def all_profiles() -> List[str]:
        return sorted(list(ID_TO_SLUG.values()))

    @staticmethod
    def all_stable_ids() -> List[str]:
        return [CONTROLLER] + sorted(list(ROSTER.keys()))
