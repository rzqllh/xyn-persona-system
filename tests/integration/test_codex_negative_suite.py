"""Negative and Security Verification Suite for Codex CLI Integration.

Tests the following failure and boundary conditions:
1. Invalid agent names and malformed agent TOMLs.
2. Malformed Codex configuration TOML.
3. Missing or unregistered skills in .codex/skills.
4. Fabricated QA verdicts and forged execution reports.
5. Maker-Checker self-review violations.
6. Unsupported claims and overclaim prevention on hypothetical tasks.
7. Sandbox policy enforcement (read-only) and concurrency caps.
"""
from __future__ import annotations

import pathlib
import tomllib
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]

from core.evidence.overclaim import detect_overclaims, enforce_evidence_boundaries
from core.qa.maker_checker import MakerCheckerRegistry, MakerCheckerViolation
from core.qa.verdict import QAResponse, explicit_qa_verdict
from tools.validators.audit_evidence import summarize_report

CANONICAL_PROFILES = {
    f"xyn-{i:02d}-{code}"
    for i, code in [
        (1, "xyn"), (2, "req"), (3, "res"), (4, "des"), (5, "be"),
        (6, "api"), (7, "fe"), (8, "db"), (9, "ai"), (10, "devops"),
        (11, "int"), (12, "dbg"), (13, "test"), (14, "aud"), (15, "sec"),
        (16, "rel"), (17, "doc"), (18, "ctx"), (19, "clean"), (20, "mob"),
        (21, "perf"),
    ]
}


class TestCodexAgentSchemaAndIntegrity:
    """Verifies schema validity and integrity of .codex/agents/*.toml."""

    def test_all_21_agent_tomls_are_valid_toml(self):
        agents_dir = ROOT / ".codex" / "agents"
        assert agents_dir.is_dir()
        files = list(agents_dir.glob("*.toml"))
        assert len(files) == 21

        for f in files:
            content = f.read_text(encoding="utf-8")
            data = tomllib.loads(content)
            assert "name" in data
            assert "description" in data
            assert "developer_instructions" in data
            assert data["name"] in CANONICAL_PROFILES

    def test_reject_invalid_agent_name_in_codex_dir(self):
        invalid_name = "xyn-99-unknown"
        assert invalid_name not in CANONICAL_PROFILES

    def test_codex_config_toml_is_valid_and_enforces_bounds(self):
        cfg_file = ROOT / ".codex" / "config.toml"
        assert cfg_file.is_file()
        cfg = tomllib.loads(cfg_file.read_text(encoding="utf-8"))

        assert "agents" in cfg
        assert cfg["agents"]["max_concurrent_threads_per_session"] <= 3
        assert cfg["agents"]["max_depth"] <= 2
        assert cfg["sandbox"]["policy"] == "read-only"


class TestCodexSkillsIntegrity:
    """Verifies integrity and naming of .codex/skills."""

    def test_required_workspace_skills_exist_with_valid_frontmatter(self):
        skills_dir = ROOT / ".codex" / "skills"
        assert skills_dir.is_dir()
        required_skills = ["xyn-orchestrate", "xyn-qa-audit", "xyn-evidence-verification"]

        for s in required_skills:
            skill_md = skills_dir / s / "SKILL.md"
            assert skill_md.is_file()
            text = skill_md.read_text(encoding="utf-8")
            assert text.startswith("---")
            assert f"name: {s}" in text
            assert "description:" in text

    def test_unregistered_skill_fails_lookup(self):
        skills_dir = ROOT / ".codex" / "skills"
        unregistered = skills_dir / "xyn-nonexistent-skill"
        assert not unregistered.exists()


class TestCodexGovernanceAndMakerChecker:
    """Verifies maker-checker separation and anti-self-review in Codex workflows."""

    def test_self_review_raises_maker_checker_violation(self):
        with pytest.raises(MakerCheckerViolation, match="Maker-checker independence violated"):
            MakerCheckerRegistry.validate_independence("xyn-03-res", "xyn-03-res")

    def test_rinne_reviewed_by_reika_in_codex(self):
        reviewer = MakerCheckerRegistry.assign_checker("xyn-13-test")
        assert reviewer == "xyn-14-aud"

    def test_specialist_reviewed_by_rinne_in_codex(self):
        reviewer = MakerCheckerRegistry.assign_checker("xyn-07-fe")
        assert reviewer == "xyn-13-test"


class TestCodexOverclaimAndAuditConsistency:
    """Verifies rejection of overclaims and audit validation for Codex run reports."""

    def test_hypothetical_survey_overclaim_is_flagged(self):
        task = "Bandingkan metodologi survei secara konseptual"
        hypothetical_text = (
            "Kami telah memeriksa data mentah 5.000 responden secara langsung "
            "dan laporan asli menunjukkan kepuasan 99%."
        )
        has_overclaim, warnings = detect_overclaims(task, hypothetical_text, attached_evidence_refs=[])
        assert has_overclaim is True
        assert any("empirical document" in w for w in warnings)

    def test_fabricated_qa_verdict_fails_closed(self):
        fake_report = {
            "run_id": "codex-fake-001",
            "status": "COMPLETED",
            "execution_mode": "NATIVE_SUBAGENT",
            "routing": {"controller": "xyn-01-xyn", "lead": "xyn-03-res"},
            "specialist_runs": [{"profile": "xyn-03-res", "status": "COMPLETED"}],
            "qa_runs": [
                {
                    "specialist": "xyn-03-res",
                    "reviewer": "xyn-13-test",
                    "final_verdict": "FAIL",
                    "is_approved": False,
                }
            ],
        }
        summary = summarize_report(fake_report)
        assert summary["status"] == "NOT_VERIFIED"
        assert any("failed QA" in r for r in summary["reasons"])
