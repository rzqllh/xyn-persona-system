"""XYN Persona Role Catalog and Capabilities."""
from __future__ import annotations

from typing import Dict, List, Set

from ..routing.roster import CONTROLLER, QA_AUDITOR, QA_PRIMARY, ROSTER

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
        code_clean = code.strip().lower()
        if code_clean in (CONTROLLER, "01-xyn", "xyn", "xyn-xyn"):
            return "Ritsuka - Main Orchestrator and Controller"
        if code_clean in ROSTER:
            return ROSTER[code_clean]
        # Match by suffix (e.g., 'be', '05-be') or partial key
        for k, desc in ROSTER.items():
            if k.endswith(f"-{code_clean}") or k == f"xyn-{code_clean}":
                return desc
        return "Unknown role"

    @staticmethod
    def all_profiles() -> List[str]:
        return [CONTROLLER] + sorted(list(ROSTER.keys()))
