"""Maker-Checker Separation and Independence Rules.

Ensures that the author (maker) of a deliverable cannot review their own work,
that reviewers evaluate deliverables against primary evidence rather than accepting
the maker's rationale, and that critical findings (S0/S1) block release.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Set, Tuple

from ..routing.roster import QA_AUDITOR, QA_PRIMARY, ROSTER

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
        - Rinne (xyn-13-test) reviews all specialists.
        - Reika (xyn-14-aud) reviews Rinne.
        - Maker cannot be their own checker.
        """
        if maker == QA_PRIMARY:
            checker = QA_AUDITOR
        else:
            checker = QA_PRIMARY

        if maker == checker:
            raise MakerCheckerViolation(f"Maker cannot be their own checker: {maker}")
        return checker

    @staticmethod
    def validate_independence(maker: str, checker: str) -> None:
        """Assert that maker and checker are distinct individuals."""
        if maker == checker:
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
