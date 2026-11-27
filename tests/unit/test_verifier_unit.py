"""Unit tests for QA coordinator, prompt builders, and bounded review workflows."""
from __future__ import annotations

from core.qa.verifier import (
    QACoordinator,
    build_qa_clarification_prompt,
    build_qa_prompt,
    build_revision_prompt,
)


def test_build_prompts():
    qa_p = build_qa_prompt("Fix auth bug", "05_xyn_kanade-backend", "def fix(): pass")
    assert "mandatory independent QA" in qa_p
    assert "Fix auth bug" in qa_p
    assert "05_xyn_kanade-backend" in qa_p

    clarify_p = build_qa_clarification_prompt(qa_p, "Looks fine to me")
    assert "CORRECTION NOTICE" in clarify_p

    rev_p = build_revision_prompt("Fix auth bug", "def fix(): pass", "Missing CSRF token check.")
    assert "Missing CSRF token check" in rev_p
    assert "revised deliverable" in rev_p


def test_qa_coordinator_immediate_pass():
    def mock_runner(profile: str, prompt: str):
        # Rinne passes BE deliverable with reasoning
        return 0, "The logic is sound and handles edge cases.\n\nVERDICT: PASS", ""

    coord = QACoordinator(mock_runner)
    trace = coord.review_deliverable("Task 1", "05_xyn_kanade-backend", "deliverable content")

    assert trace["reviewer"] == "13_xyn_rinne-tester"
    assert trace["final_verdict"] == "PASS"
    assert trace["is_approved"] is True
    assert trace["clarification_done"] is False
    assert trace["revision_done"] is False


def test_qa_coordinator_independent_auditor_for_tester():
    # If the deliverable is authored by 13_xyn_rinne-tester (Rinne), maker-checker must assign 14_xyn_reika-auditor (Reika)
    def mock_runner(profile: str, prompt: str):
        assert profile == "14_xyn_reika-auditor"
        return 0, "Test suite reviewed and verified.\n\nVERDICT: PASS", ""

    coord = QACoordinator(mock_runner)
    trace = coord.review_deliverable("Test test suite", "13_xyn_rinne-tester", "def test_all(): pass")

    assert trace["reviewer"] == "14_xyn_reika-auditor"
    assert trace["is_approved"] is True


def test_qa_coordinator_clarification_on_malformed_verdict():
    calls = []

    def mock_runner(profile: str, prompt: str):
        calls.append((profile, prompt))
        if len(calls) == 1:
            # First output lacks verdict line
            return 0, "I looked at the code and it looks okay.", ""
        # Second output (clarification) provides explicit verdict
        return 0, "After clarification, reasoning is verified.\n\nVERDICT: PASS", ""

    coord = QACoordinator(mock_runner)
    trace = coord.review_deliverable("Task 2", "06_xyn_kotone-api", "API schema")

    assert len(calls) == 2
    assert trace["clarification_done"] is True
    assert trace["final_verdict"] == "PASS"
    assert trace["is_approved"] is True


def test_qa_coordinator_bounded_revision_on_fail():
    calls = []

    def mock_runner(profile: str, prompt: str):
        calls.append((profile, prompt))
        if len(calls) == 1:
            # Rinne initially rejects because of missing validation
            return 0, "Critique: Input validation is missing on email.\n\nVERDICT: FAIL", ""
        if len(calls) == 2:
            # Specialist revises deliverable
            assert profile == "05_xyn_kanade-backend"
            return 0, "def fix(): validate_email(email); pass", ""
        if len(calls) == 3:
            # Rinne re-reviews revised deliverable
            assert profile == "13_xyn_rinne-tester"
            return 0, "Validation is now properly handled.\n\nVERDICT: PASS", ""
        return 1, "", "Unexpected call"

    coord = QACoordinator(mock_runner)
    trace = coord.review_deliverable("Task 3", "05_xyn_kanade-backend", "initial broken code")

    assert len(calls) == 3
    assert trace["revision_done"] is True
    assert "validate_email" in trace["final_deliverable"]
    assert trace["final_verdict"] == "PASS"
    assert trace["is_approved"] is True
