"""Maker-Checker Separation and Independence Rules.

Ensures that the author (maker) of a deliverable cannot review their own work,
that reviewers evaluate deliverables against primary evidence rather than accepting
the maker's rationale, and that critical findings (S0/S1) block release.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Set, Tuple

from ..routing.roster import (
    _GOVERNANCE,
    QA_AUDITOR,
    QA_PRIMARY,
    ROSTER,
    get_reviewer_for,
    normalize_profile_id,
)

S0_CRITICAL = "S0"
S1_HIGH = "S1"
S2_MEDIUM = "S2"
S3_LOW = "S3"
BLOCKING_SEVERITIES: Set[str] = {S0_CRITICAL, S1_HIGH}


class MakerCheckerViolation(Exception):
    """Raised when maker-checker independence or gating rules are violated."""
    pass


class MakerCheckerRegistry:
    """Manages reviewer assignment and enforces maker-checker separation."""

    @staticmethod
    def assign_checker(maker: str) -> str:
        """Assign an independent reviewer for a given maker profile.
        
        Invariant:
        - Rinne reviews all specialists.
        - Reika reviews Rinne.
        - Maker cannot be their own checker.
        """
        checker = get_reviewer_for(maker)
        norm_m = normalize_profile_id(maker) or maker
        norm_c = normalize_profile_id(checker) or checker
        if norm_m == norm_c:
            raise MakerCheckerViolation(f"Maker cannot be their own checker: {maker}")
        return checker

    @staticmethod
    def assign_peer_reviewers(maker: str) -> Tuple[str, ...]:
        """Return ordered peer reviewer IDs from governance.json for the given maker."""
        stable_id = normalize_profile_id(maker)
        if stable_id is None:
            raise MakerCheckerViolation(f"Unknown maker profile: {maker!r}")
        key = stable_id[:6].upper()
        entry = _GOVERNANCE["reviewers"][key]
        if entry["status"] == "PROVISIONAL":
            raise MakerCheckerViolation(f"Checker mapping for {key} is PROVISIONAL.")
        return tuple(normalize_profile_id(c) or c for c in entry["candidates"])

    @staticmethod
    def validate_independence(maker: str, checker: str) -> None:
        """Assert that maker and checker are distinct individuals."""
        norm_m = normalize_profile_id(maker) or maker
        norm_c = normalize_profile_id(checker) or checker
        if norm_m == norm_c:
            raise MakerCheckerViolation(
                f"Maker-checker independence violated: {maker} attempted self-review."
            )

    @staticmethod
    def is_blocked_by_severity(findings: List[Dict[str, str]]) -> Tuple[bool, List[str]]:
        """Check if any findings contain blocking severity (S0 or S1).
        
        Returns:
            (is_blocked, list_of_blocking_descriptions)
        """
        blockers = []
        for f in findings:
            sev = f.get("severity", "").upper()
            if sev in BLOCKING_SEVERITIES:
                blockers.append(f"[{sev}] {f.get('description', 'Unspecified issue')}")
        return bool(blockers), blockers
