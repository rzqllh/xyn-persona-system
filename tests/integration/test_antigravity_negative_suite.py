"""Negative and Adversarial Verification Suite for Antigravity CLI Integration.

Tests the following failure and boundary conditions:
1. Fabricated evidence and unverified empirical claims.
2. Unverified statistical assertions on non-probability samples.
3. Reviewer failures (FAIL / BLOCKED) and Maker-Checker self-review violations.
4. Wrong persona identities and forbidden CLI direct launches.
5. Forbidden tool access and read-only policy enforcement.
"""
from __future__ import annotations

import json
import pathlib
import shutil
import subprocess
import sys
import unittest
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]

from core.evidence.overclaim import detect_overclaims, enforce_evidence_boundaries
from core.qa.maker_checker import MakerCheckerRegistry, MakerCheckerViolation
from core.qa.verdict import QAResponse, explicit_qa_verdict
from tools.validators.audit_evidence import summarize_report


class TestNegativeFabricatedEvidence:
    """Verifies rejection of fabricated evidence and forged execution reports."""

    def test_fabricated_report_with_missing_qa_is_rejected(self):
        fake_report = {
            "run_id": "fake-run-001",
            "status": "COMPLETED",
            "execution_mode": "NATIVE_SUBAGENT",
            "routing": {"controller": "01_xyn_ritsuka-orchestrator", "lead": "03_xyn_fuyuka-researcher"},
            "specialist_runs": [
                {"profile": "03_xyn_fuyuka-researcher", "status": "COMPLETED"}
            ],
            "qa_runs": [],  # Missing QA run!
        }
        summary = summarize_report(fake_report)
        assert summary["status"] == "NOT_VERIFIED"
        assert any("no corresponding QA record" in r for r in summary["reasons"])

    def test_forged_qa_approval_with_fail_verdict_is_rejected(self):
        fake_report = {
            "run_id": "fake-run-002",
            "status": "COMPLETED",
            "execution_mode": "NATIVE_SUBAGENT",
            "routing": {"controller": "01_xyn_ritsuka-orchestrator", "lead": "03_xyn_fuyuka-researcher"},
            "specialist_runs": [
                {"profile": "03_xyn_fuyuka-researcher", "status": "COMPLETED"}
            ],
            "qa_runs": [
                {
                    "specialist": "03_xyn_fuyuka-researcher",
                    "reviewer": "13_xyn_rinne-tester",
                    "final_verdict": "FAIL",
                    "is_approved": True,  # Contradiction: FAIL marked as approved
                }
            ],
        }
        summary = summarize_report(fake_report)
        assert summary["status"] == "NOT_VERIFIED"
        assert any("failed QA with verdict FAIL" in r for r in summary["reasons"])


class TestNegativeStatisticalClaims:
    """Verifies detection of unverified statistical claims and fabricated numbers."""

    def test_overclaim_detected_for_unverified_dataset_access(self):
        task = "Bandingkan metodologi survei A dan B secara konseptual"
        fabricated_synthesis = (
            "Saya telah memeriksa data mentah dan laporan asli menunjukkan bahwa kepuasan 94.2%."
        )
        has_overclaim, warnings = detect_overclaims(task, fabricated_synthesis, attached_evidence_refs=[])
        assert has_overclaim is True
        assert any("empirical document" in w for w in warnings)

    def test_spurious_precision_warning_on_unverified_extrapolation(self):
        task = "Bandingkan survei A dan B secara hipotetis"
        bad_synthesis = "Survei B pasti lebih akurat karena 5.000 responden merefleksikan seluruh populasi."
        clean, had_oc, _ = enforce_evidence_boundaries(task, bad_synthesis, attached_evidence_refs=[])
        assert had_oc is True
        assert "Catatan Bukti" in clean


class TestNegativeReviewerFailures:
    """Verifies that QA reviewer rejections and self-review violations fail closed."""

    def test_reviewer_fail_verdict_parsed_correctly(self):
        raw_output = (
            "VERDICT: FAIL\n"
            "Alasan penolakan: Metodologi sampling cacat total. "
            "Tidak ada mitigasi selection bias dan data berisiko tinggi."
        )
        res = QAResponse.from_text(raw_output, reviewer="13_xyn_rinne-tester")
        assert res.is_passing is False
        assert res.verdict.value == "FAIL"

    def test_reviewer_blocked_verdict_parsed_correctly(self):
        raw_output = (
            "VERDICT: BLOCKED\n"
            "Alasan: Data referensi tidak dapat diakses dan izin runtime belum diberikan."
        )
        res = QAResponse.from_text(raw_output, reviewer="13_xyn_rinne-tester")
        assert res.is_passing is False
        assert res.verdict.value == "BLOCKED"

    def test_maker_checker_forbids_self_review(self):
        with pytest.raises(MakerCheckerViolation, match="Maker-checker independence violated"):
            MakerCheckerRegistry.validate_independence("13_xyn_rinne-tester", "13_xyn_rinne-tester")

    def test_maker_checker_routes_rinne_to_reika(self):
        checker = MakerCheckerRegistry.assign_checker("13_xyn_rinne-tester")
        assert checker == "14_xyn_reika-auditor"


@unittest.skipUnless(
    shutil.which("agy"),
    "live persona identity probes require the Antigravity CLI (agy) on PATH",
)
class TestNegativePersonaIdentities(unittest.TestCase):
    """Verifies error handling for wrong or nonexistent persona identities."""

    def test_cli_rejects_nonexistent_agent_identity(self):
        res = subprocess.run(
            ["agy", "--agent", "xyn-99-nonexistent", "-p", "ping"],
            capture_output=True,
            text=True,
            cwd=str(ROOT),
        )
        assert res.returncode != 0
        if "Access is denied" in res.stderr and "installation_id" in res.stderr:
            pytest.skip("CLI installation_id locked by active Antigravity session")
        assert "unknown agent" in res.stderr or "unknown agent" in res.stdout

    def test_cli_rejects_direct_launch_of_subagent_specialist(self):
        # Specialists have mainAgent: false, subagent: true
        res = subprocess.run(
            ["agy", "--agent", "03_xyn_fuyuka-researcher", "-p", "ping"],
            capture_output=True,
            text=True,
            cwd=str(ROOT),
        )
        assert res.returncode != 0
        if "Access is denied" in res.stderr and "installation_id" in res.stderr:
            pytest.skip("CLI installation_id locked by active Antigravity session")
        assert "unknown agent" in res.stderr or "unknown agent" in res.stdout


class TestNegativeForbiddenToolAccess:
    """Verifies sandbox policy and command execution constraints on specialist agents."""

    def test_all_workspace_agents_enforce_sandbox_policy(self):
        agents_dir = ROOT / ".agents" / "agents"
        for md_file in agents_dir.glob("*.md"):
            content = md_file.read_text(encoding="utf-8")
            assert "commandExecutionPolicy: sandbox" in content, (
                f"Agent {md_file.name} missing commandExecutionPolicy: sandbox"
            )

    def test_specialist_agents_are_quarantined_as_subagents_only(self):
        agents_dir = ROOT / ".agents" / "agents"
        for md_file in agents_dir.glob("*.md"):
            name = md_file.stem
            content = md_file.read_text(encoding="utf-8")
            if name == "01_xyn_ritsuka-orchestrator":
                assert "mainAgent: true" in content
                assert "subagent: false" in content
            else:
                assert "mainAgent: false" in content
                assert "subagent: true" in content
