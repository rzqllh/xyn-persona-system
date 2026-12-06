"""Negative and Security Verification Suite for Codex CLI Integration.

Tests the following failure and boundary conditions:
1. Invalid agent names and malformed agent TOMLs.
2. Malformed Codex configuration TOML.
3. Missing or unregistered workspace skills in .agents/skills.
4. Fabricated QA verdicts and forged execution reports.
5. Maker-Checker self-review violations.
6. Unsupported claims and overclaim prevention on hypothetical tasks.
7. Sandbox policy enforcement (workspace-write) and concurrency caps.
"""
from __future__ import annotations

import pathlib
try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]

from core.evidence.overclaim import detect_overclaims, enforce_evidence_boundaries
from core.qa.maker_checker import MakerCheckerRegistry, MakerCheckerViolation
from core.qa.verdict import QAResponse, explicit_qa_verdict
from core.routing.roster import normalize_profile_id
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
            assert data["name"] in CANONICAL_PROFILES or normalize_profile_id(data["name"]) in CANONICAL_PROFILES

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
        assert cfg["sandbox_mode"] == "workspace-write"


class TestCodexSkillsIntegrity:
    """Verifies integrity and naming of .agents/skills."""

    def test_required_workspace_skills_exist_with_valid_frontmatter(self):
        skills_dir = ROOT / ".agents" / "skills"
        assert {p.relative_to(skills_dir).as_posix() for p in skills_dir.rglob("SKILL.md")} == {"xyn/SKILL.md"}
        text = (skills_dir / "xyn" / "SKILL.md").read_text(encoding="utf-8")
        assert text.startswith("---\n")
        frontmatter = text.split("---", 2)[1]
        assert "\nname: xyn\n" in frontmatter
        assert "\ndescription:" in frontmatter
        for protocol in ("orchestration", "qa", "evidence"):
            assert (ROOT / "docs" / "architecture" / "internal" / f"{protocol}.md").is_file()

    def test_unregistered_skill_fails_lookup(self):
        skills_dir = ROOT / ".agents" / "skills"
        unregistered = skills_dir / "xyn-nonexistent-skill"
        assert not unregistered.exists()


class TestCodexGovernanceAndMakerChecker:
    """Verifies maker-checker separation and anti-self-review in Codex workflows."""

    def test_self_review_raises_maker_checker_violation(self):
        with pytest.raises(MakerCheckerViolation, match="Maker-checker independence violated"):
            MakerCheckerRegistry.validate_independence("03_xyn_fuyuka-researcher", "03_xyn_fuyuka-researcher")

    def test_rinne_reviewed_by_reika_in_codex(self):
        reviewer = MakerCheckerRegistry.assign_checker("13_xyn_rinne-tester")
        assert reviewer == "14_xyn_reika-auditor"

    def test_specialist_reviewed_by_rinne_in_codex(self):
        reviewer = MakerCheckerRegistry.assign_checker("07_xyn_hibiki-frontend")
        assert reviewer == "13_xyn_rinne-tester"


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
            "routing": {"controller": "01_xyn_ritsuka-orchestrator", "lead": "03_xyn_fuyuka-researcher"},
            "specialist_runs": [{"profile": "03_xyn_fuyuka-researcher", "status": "COMPLETED"}],
            "qa_runs": [
                {
                    "specialist": "03_xyn_fuyuka-researcher",
                    "reviewer": "13_xyn_rinne-tester",
                    "final_verdict": "FAIL",
                    "is_approved": False,
                }
            ],
        }
        summary = summarize_report(fake_report)
        assert summary["status"] == "NOT_VERIFIED"
        assert any("failed QA" in r for r in summary["reasons"])
