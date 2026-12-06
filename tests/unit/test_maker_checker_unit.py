"""Unit tests for Maker-Checker separation and severity gating."""
from __future__ import annotations

import pytest
from core.qa.maker_checker import MakerCheckerRegistry, MakerCheckerViolation


def test_assign_checker_normal_specialists():
    # Specialists are checked by Rinne (13_xyn_rinne-tester)
    assert MakerCheckerRegistry.assign_checker("03_xyn_fuyuka-researcher") == "13_xyn_rinne-tester"
    assert MakerCheckerRegistry.assign_checker("05_xyn_kanade-backend") == "13_xyn_rinne-tester"
    assert MakerCheckerRegistry.assign_checker("15_xyn_sae-security") == "13_xyn_rinne-tester"


def test_assign_checker_for_rinne():
    # When Rinne is the maker, Reika (14_xyn_reika-auditor) reviews Rinne
    assert MakerCheckerRegistry.assign_checker("13_xyn_rinne-tester") == "14_xyn_reika-auditor"


def test_validate_independence():
    # Independent passes
    MakerCheckerRegistry.validate_independence("03_xyn_fuyuka-researcher", "13_xyn_rinne-tester")
    MakerCheckerRegistry.validate_independence("13_xyn_rinne-tester", "14_xyn_reika-auditor")

    # Self-review raises violation
    with pytest.raises(MakerCheckerViolation, match="self-review"):
        MakerCheckerRegistry.validate_independence("13_xyn_rinne-tester", "13_xyn_rinne-tester")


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


def test_unified_governance_catalog_agreement_across_all_21_personas():
    from core.governance.engine import CATALOG, reviewer_chain
    from core.routing.roster import ID_TO_SLUG, get_reviewer_for, normalize_profile_id

    for pid, meta in CATALOG["reviewers"].items():
        assert meta["status"] == "CANONICAL"
        stable_id = normalize_profile_id(pid)
        slug = ID_TO_SLUG[stable_id]
        assert MakerCheckerRegistry.assign_checker(stable_id) == get_reviewer_for(stable_id)
        assert MakerCheckerRegistry.assign_checker(slug) == ID_TO_SLUG[get_reviewer_for(stable_id)]
        expected_peers = tuple(normalize_profile_id(c) for c in meta["candidates"])
        assert MakerCheckerRegistry.assign_peer_reviewers(stable_id) == expected_peers
        assert reviewer_chain((stable_id,), "TIER_1_PATCH") == (expected_peers[0],)
    assert MakerCheckerRegistry.assign_peer_reviewers("XYN-14") == ("xyn-15-sec", "xyn-16-rel")
