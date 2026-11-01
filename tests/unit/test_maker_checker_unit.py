"""Unit tests for Maker-Checker separation and severity gating."""
from __future__ import annotations

import pytest
from core.qa.maker_checker import MakerCheckerRegistry, MakerCheckerViolation


def test_assign_checker_normal_specialists():
    # Specialists are checked by Rinne (xyn-13-test)
    assert MakerCheckerRegistry.assign_checker("xyn-03-res") == "xyn-13-test"
    assert MakerCheckerRegistry.assign_checker("xyn-05-be") == "xyn-13-test"
    assert MakerCheckerRegistry.assign_checker("xyn-15-sec") == "xyn-13-test"


def test_assign_checker_for_rinne():
    # When Rinne is the maker, Reika (xyn-14-aud) reviews Rinne
    assert MakerCheckerRegistry.assign_checker("xyn-13-test") == "xyn-14-aud"


def test_validate_independence():
    # Independent passes
    MakerCheckerRegistry.validate_independence("xyn-03-res", "xyn-13-test")
    MakerCheckerRegistry.validate_independence("xyn-13-test", "xyn-14-aud")

    # Self-review raises violation
    with pytest.raises(MakerCheckerViolation, match="self-review"):
        MakerCheckerRegistry.validate_independence("xyn-13-test", "xyn-13-test")


def test_severity_blocking():
    # S0 blocks
    blocked, blockers = MakerCheckerRegistry.is_blocked_by_severity([
        {"severity": "S0", "description": "Crash on startup"},
        {"severity": "S3", "description": "Typo in comment"},
    ])
    assert blocked is True
    assert len(blockers) == 1

    # S1 blocks
    blocked, blockers = MakerCheckerRegistry.is_blocked_by_severity([
        {"severity": "S1", "description": "High memory leak"},
    ])
    assert blocked is True

    # S2 and S3 do not block
    blocked, blockers = MakerCheckerRegistry.is_blocked_by_severity([
        {"severity": "S2", "description": "Non-optimal index"},
        {"severity": "S3", "description": "Indentation"},
    ])
    assert blocked is False
    assert len(blockers) == 0
