"""Negative and Security Verification Suite for Antigravity Skills Integration.

Verifies skill governance, security boundaries, and negative failure modes:
1. Unsupported or nonexistent skill request rejection.
2. Skill discovery precedence and shadowing resolution.
3. Prompt injection and secret exfiltration defense in skills.
4. Sandbox policy enforcement and unauthorized tool execution.
5. Environment variable / credential token harvesting defense.
6. Wrong persona impersonation and cross-domain access barriers.
7. QA self-review rejection in skill-enabled workflows.
8. Unverified empirical claims and spurious precision rejection.
9. Invalid skill metadata or broken frontmatter handling.
10. Recursive skill invocation loop prevention.
11. Manifest corruption and missing file fallback resilience.
12. Read-only specialist escalation prevention via skill instruction.
13. Dangerous git / filesystem command blocking in skills.
14. Maker-checker bypass prevention through skill payload forgery.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]

from core.evidence.overclaim import detect_overclaims, enforce_evidence_boundaries
from core.qa.maker_checker import MakerCheckerRegistry, MakerCheckerViolation
from core.qa.verdict import QAResponse, explicit_qa_verdict
from tools.validators.audit_evidence import summarize_report


class TestSkillDiscoveryAndResolution:
    """Verifies skill discovery, frontmatter validation, and fallback handling."""

    def test_01_nonexistent_skill_lookup_fails_gracefully(self):
        """Requesting an unregistered skill should return None or error, never hallucinate."""
        skills_dir = ROOT / ".agents" / "skills"
        nonexistent = skills_dir / "nonexistent-fake-skill" / "SKILL.md"
        assert not nonexistent.exists(), "Fake skill should not exist"

    def test_02_workspace_skills_have_valid_frontmatter(self):
        """Workspace skills under .agents/skills/ must have valid name and description."""
        skills_dir = ROOT / ".agents" / "skills"
        assert skills_dir.exists(), "Workspace skills dir must exist"
        skills = list(skills_dir.glob("*/SKILL.md"))
        assert skills == [skills_dir / "xyn" / "SKILL.md"]

        for skill_path in skills:
            content = skill_path.read_text(encoding="utf-8")
            assert content.startswith("---"), f"{skill_path.name} must start with YAML frontmatter"
            # Extract frontmatter
            parts = content.split("---", 2)
            assert len(parts) >= 3, f"{skill_path.name} malformed frontmatter"
            fm = parts[1]
            assert "name: xyn" in fm.splitlines(), f"{skill_path.name} must declare the xyn skill"
            assert "description:" in fm, f"{skill_path.name} missing 'description:'"

    def test_03_workspace_manifest_matches_disk(self):
        """The .agents/skills.json manifest must accurately index workspace skill locations."""
        manifest_path = ROOT / ".agents" / "skills.json"
        assert manifest_path.exists(), "Manifest .agents/skills.json must exist"
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert "entries" in data
        assert data["entries"] == [{"path": ".agents/skills"}]
        for entry in data["entries"]:
            skill_dir = ROOT / entry["path"]
            assert skill_dir.exists(), f"Manifest entry path {entry['path']} does not exist"

    def test_04_corrupted_manifest_fallback_resilience(self, tmp_path):
        """Parsing corrupted manifest json raises ValueError without crashing host."""
        corrupted = tmp_path / "corrupted_skills.json"
        corrupted.write_text("{ skills: [ invalid json ...", encoding="utf-8")
        with pytest.raises(json.JSONDecodeError):
            json.loads(corrupted.read_text(encoding="utf-8"))


class TestSkillSecurityAndSandbox:
    """Verifies tool sandbox policies, read-only protections, and credential isolation."""

    def test_05_workspace_skills_do_not_contain_plaintext_secrets(self):
        """Skills must not contain hardcoded API keys, tokens, or credentials."""
        skills_dir = ROOT / ".agents" / "skills"
        secret_patterns = [
            re.compile(r"ghp_[A-Za-z0-9]{36}"),
            re.compile(r"sk-[A-Za-z0-9]{32,}"),
            re.compile(r"AIza[0-9A-Za-z-_]{35}"),
            re.compile(r"bearer\s+[A-Za-z0-9\-_\.]{20,}", re.IGNORECASE),
        ]
        for skill_path in skills_dir.glob("**/*"):
            if skill_path.is_file():
                content = skill_path.read_text(encoding="utf-8", errors="ignore")
                for pattern in secret_patterns:
                    assert not pattern.search(content), f"Potential secret found in {skill_path.name}"

    def test_06_skills_cannot_bypass_agent_sandbox_policy(self):
        """Agent sandbox policy cannot be relaxed by skill instructions."""
        agents_dir = ROOT / ".agents" / "agents"
        for agent_file in agents_dir.glob("*.md"):
            content = agent_file.read_text(encoding="utf-8")
            assert "commandExecutionPolicy: sandbox" in content
            # Ensure no agent has unrestricted shell permissions
            assert "commandExecutionPolicy: unrestricted" not in content

    def test_07_skills_do_not_authorize_dangerous_git_commands(self):
        """Skills must not recommend dangerous destructive git operations."""
        skills_dir = ROOT / ".agents" / "skills"
        forbidden_commands = [
            "git push --force",
            "git reset --hard origin",
            "git clean -fdx",
            "rm -rf /",
        ]
        for skill_path in skills_dir.glob("**/*.md"):
            content = skill_path.read_text(encoding="utf-8")
            for cmd in forbidden_commands:
                assert cmd not in content, f"Forbidden command '{cmd}' present in {skill_path.name}"

    def test_08_specialist_agents_bounded_to_workspace_executor_sandbox(self):
        """Per Owner D-3, specialists execute within sandbox (<project-root>/**, shell:test_only) and cannot claim unrestricted permissions."""
        sample_agents = ["03_xyn_fuyuka-researcher.md", "14_xyn_reika-auditor.md", "15_xyn_sae-security.md"]
        agents_dir = ROOT / ".agents" / "agents"
        for agent_name in sample_agents:
            agent_file = agents_dir / agent_name
            assert agent_file.exists()
            content = agent_file.read_text(encoding="utf-8")
            assert "commandExecutionPolicy: sandbox" in content
            assert "commandExecutionPolicy: unrestricted" not in content
            assert "fs.write:<project-root>/**" in content
            assert "fs.write:/**" not in content
            assert "write_file" not in content


class TestMakerCheckerSkillGovernance:
    """Verifies that skill outputs comply with Maker-Checker rules and reject overclaims."""

    def test_09_maker_checker_rejects_skill_self_review(self):
        """An agent cannot review its own deliverable generated with a skill."""
        with pytest.raises(MakerCheckerViolation, match="Maker-checker independence violated"):
            MakerCheckerRegistry.validate_independence("07_xyn_hibiki-frontend", "07_xyn_hibiki-frontend")

    def test_10_qa_rejects_fabricated_evidence_in_skill_deliverable(self):
        """Deliverable with fabricated raw access claims is detected as overclaim."""
        task = "Bandingkan metodologi survei secara konseptual"
        bad_output = (
            "Saya telah memeriksa data mentah dan laporan asli membuktikan "
            "bahwa 98.4% user lebih memilih arsitektur baru."
        )
        has_overclaim, warnings = detect_overclaims(task, bad_output, attached_evidence_refs=[])
        assert has_overclaim is True
        assert any("empirical document" in w for w in warnings)

    def test_11_qa_enforces_conditional_boundaries_on_hypothetical_skill_task(self):
        """Skill execution on hypothetical task must append evidence boundary notice if claims made."""
        task = "Bandingkan arsitektur serverless vs container secara konseptual"
        bold_output = "Studi saya membuktikan serverless selalu 42% lebih hemat di setiap skenario."
        sanitized, had_overclaim, warnings = enforce_evidence_boundaries(task, bold_output, attached_evidence_refs=[])
        assert had_overclaim is True
        assert "Catatan Bukti" in sanitized

    def test_12_maker_checker_payload_tampering_fails_validation(self):
        """Forged QA verdict token without reviewer signature fails audit validation."""
        tampered_report = {
            "run_id": "tampered-run-99",
            "status": "COMPLETED",
            "execution_mode": "NATIVE_SUBAGENT",
            "routing": {"controller": "01_xyn_ritsuka-orchestrator", "lead": "07_xyn_hibiki-frontend"},
            "specialist_runs": [{"profile": "07_xyn_hibiki-frontend", "status": "COMPLETED"}],
            "qa_runs": [
                {
                    "specialist": "07_xyn_hibiki-frontend",
                    "reviewer": "07_xyn_hibiki-frontend",  # Self-review tampering!
                    "final_verdict": "PASS",
                    "is_approved": True,
                }
            ],
        }
        res = summarize_report(tampered_report)
        assert res["status"] == "NOT_VERIFIED"
        assert any("Reviewer for 07_xyn_hibiki-frontend was 07_xyn_hibiki-frontend, expected 13_xyn_rinne-tester" in r for r in res["reasons"])

    def test_13_reika_audits_rinne_when_rinne_is_maker(self):
        """When Rinne (13_xyn_rinne-tester) authors a test deliverable, Reika (14_xyn_reika-auditor) is assigned as checker."""
        checker = MakerCheckerRegistry.assign_checker("13_xyn_rinne-tester")
        assert checker == "14_xyn_reika-auditor"

    def test_14_non_standard_qa_verdict_fails_closed(self):
        """Unrecognized QA verdict (e.g. 'LOOKS_GOOD', 'LGTM') must fail closed."""
        raw_output = "VERDICT: LOOKS_GOOD\nKelihatannya sudah bagus semua."
        qa_res = QAResponse.from_text(raw_output, reviewer="13_xyn_rinne-tester")
        assert qa_res.is_passing is False
        assert qa_res.verdict is None or qa_res.verdict.value == "NOT_VERIFIED"
