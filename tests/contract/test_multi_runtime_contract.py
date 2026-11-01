"""Contract test: multi-runtime invariants and completeness."""
from __future__ import annotations

import pathlib
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
ADAPTERS_DIR = ROOT / "adapters"

ALL_21_PROFILES = [
    "xyn-01-xyn", "xyn-02-req", "xyn-03-res", "xyn-04-des", "xyn-05-be",
    "xyn-06-api", "xyn-07-fe", "xyn-08-db", "xyn-09-ai", "xyn-10-devops",
    "xyn-11-int", "xyn-12-dbg", "xyn-13-test", "xyn-14-aud", "xyn-15-sec",
    "xyn-16-rel", "xyn-17-doc", "xyn-18-ctx", "xyn-19-clean", "xyn-20-mob",
    "xyn-21-perf",
]


def test_hermes_runtime_profiles_complete():
    profiles_dir = ADAPTERS_DIR / "hermes" / "profiles"
    assert profiles_dir.is_dir()
    for p in ALL_21_PROFILES:
        pd = profiles_dir / p
        assert (pd / "SOUL.md").is_file()
        assert (pd / "STYLE.md").is_file()
        assert (pd / "ROLE.md").is_file()


def test_antigravity_cli_skills_and_agents_complete():
    skills_dir = ADAPTERS_DIR / "antigravity-cli" / "skills"
    agents_dir = ADAPTERS_DIR / "antigravity-cli" / "agents"
    assert skills_dir.is_dir()
    assert agents_dir.is_dir()

    for p in ALL_21_PROFILES:
        sd = skills_dir / f"persona-{p}"
        assert (sd / "SKILL.md").is_file()
        assert (sd / "SOUL.md").is_file()
        assert (sd / "STYLE.md").is_file()
        assert (sd / "ROLE.md").is_file()

        agent_file = agents_dir / f"{p}.md"
        assert agent_file.is_file()


def test_codex_agents_complete():
    codex_dir = ADAPTERS_DIR / "codex" / "agents"
    assert codex_dir.is_dir()
    for p in ALL_21_PROFILES:
        toml_file = codex_dir / f"{p}.toml"
        assert toml_file.is_file()


def test_workspace_custom_agents_complete():
    agents_dir = ROOT / ".agents" / "agents"
    assert agents_dir.is_dir()
    for p in ALL_21_PROFILES:
        agent_file = agents_dir / f"{p}.md"
        assert agent_file.is_file()
        content = agent_file.read_text(encoding="utf-8")
        assert f"name: {p}" in content
        assert "commandExecutionPolicy: sandbox" in content
        assert "SOUL v2.0.0-rc1" in content


def test_antigravity_ide_governance_rules_present():
    ide_dir = ADAPTERS_DIR / "antigravity-ide"
    assert (ide_dir / "README.md").is_file()
    assert (ide_dir / "rules" / "xyn-governance.md").is_file()


def test_codex_workspace_agents_complete():
    codex_agents_dir = ROOT / ".codex" / "agents"
    assert codex_agents_dir.is_dir()
    for p in ALL_21_PROFILES:
        toml_file = codex_agents_dir / f"{p}.toml"
        assert toml_file.is_file()
        content = toml_file.read_text(encoding="utf-8")
        assert f'name = "{p}"' in content
        assert "developer_instructions" in content
        assert "SOUL v2.0.0-rc1" in content


def test_codex_workspace_config_and_skills_complete():
    config_file = ROOT / ".codex" / "config.toml"
    assert config_file.is_file()
    cfg_text = config_file.read_text(encoding="utf-8")
    assert "max_concurrent_threads_per_session = 3" in cfg_text
    assert "max_depth = 2" in cfg_text

    skills_dir = ROOT / ".codex" / "skills"
    assert skills_dir.is_dir()
    for skill in ["xyn-orchestrate", "xyn-qa-audit", "xyn-evidence-verification"]:
        assert (skills_dir / skill / "SKILL.md").is_file()


def test_codex_agents_md_governance_complete():
    agents_md = ROOT / "AGENTS.md"
    assert agents_md.is_file()
    text = agents_md.read_text(encoding="utf-8")
    assert "XYN Multi-Agent Governance & System Contract" in text
    assert "Ritsuka Xyn (`xyn-01-xyn`)" in text
    assert "Rinne Xyn (`xyn-13-test`)" in text
    assert "Reika Xyn (`xyn-14-aud`)" in text
