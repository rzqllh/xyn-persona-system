"""Unit tests for Phase C-build portable targets, capability matrix, and Hermes leak guards."""
from __future__ import annotations

import json
import pathlib
import re
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.generators import build_adapters
from tools.validators import verify_portable


def test_portable_validator_passes_on_repo():
    errors, stats = verify_portable.validate_portable(ROOT, run_build_check=True)
    assert errors == [], f"Unexpected portable build validation errors: {errors}"
    assert stats["stance_cards_count"] == 20
    assert stats["single_file_ok"] is True


def test_build_rejects_a_renamed_competency_resource_before_writing(tmp_path, monkeypatch, capsys):
    marker = pathlib.Path("dist/codex/CAPABILITIES.md")
    resources = pathlib.Path("dist/codex/.xyn-resources/codex/XYN-04")
    outdated = resources / "old-method.md"
    renamed = resources / "new-method.md"
    (tmp_path / resources).mkdir(parents=True)
    (tmp_path / "personas").mkdir()
    (tmp_path / "personas" / "registry.json").write_text("[]", encoding="utf-8")
    (tmp_path / marker).write_text("old marker", encoding="utf-8")
    (tmp_path / outdated).write_bytes(b"old method")
    monkeypatch.setattr(build_adapters, "ROOT", tmp_path)
    monkeypatch.setattr(build_adapters, "collect_expected_files", lambda root: {
        marker: "new marker",
        renamed: b"new method",
    })

    assert build_adapters.main([]) == 1
    assert outdated.as_posix() in capsys.readouterr().err
    assert (tmp_path / marker).read_text(encoding="utf-8") == "old marker"
    assert (tmp_path / outdated).read_bytes() == b"old method"
    assert not (tmp_path / renamed).exists()
    assert build_adapters.main(["--check"]) == 1
    assert f"STALE_RESOURCE:{outdated.as_posix()}" in capsys.readouterr().err


def test_exact_eight_dist_targets_and_capabilities_md():
    dist_dir = ROOT / "dist"
    found = sorted(d.name for d in dist_dir.iterdir() if d.is_dir())
    assert found == sorted(verify_portable.ALLOWED_TARGETS)

    for target in verify_portable.ALLOWED_TARGETS:
        cap_file = dist_dir / target / "CAPABILITIES.md"
        assert cap_file.is_file()
        text = cap_file.read_text(encoding="utf-8")
        for n in range(1, 22):
            assert f"XYN-{n:02d}" in text
        if target == "single-file":
            rows = [ln for ln in text.splitlines() if ln.startswith("| `XYN-")]
            assert len(rows) == 21
            for row in rows:
                cols = [c.strip() for c in row.strip().strip("|").split("|")]
                for cell in cols[1:6]:
                    assert cell.startswith("ADVISORY")


def test_single_file_uses_ritsuka_split_and_within_budget():
    sf = ROOT / "dist" / "single-file" / "XYN.md"
    txt = sf.read_text(encoding="utf-8")
    assert "# Ritsuka (XYN-01) — Persona & Voice" in txt
    assert "# xyn-orchestrate — Governance & Orchestration Contract" in txt
    assert "# Ritsuka (XYN-01) — Runtime Profile" not in txt
    m = verify_portable.measure_text(txt)
    assert m["est_3_5"] <= verify_portable.SINGLE_FILE_TOKEN_BUDGET
    assert m["est_3_0"] <= verify_portable.SINGLE_FILE_TOKEN_BUDGET


def test_claude_code_frontmatter_tools_mapping_and_verbatim_slug():
    reg = json.loads((ROOT / "personas" / "registry.json").read_text(encoding="utf-8"))
    cc_agents = ROOT / "dist" / "claude-code" / ".claude" / "agents"
    assert cc_agents.is_dir()
    settings = json.loads((cc_agents.parent / "settings.json").read_text(encoding="utf-8"))
    assert settings["env"] == {
        "CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH": "2",
        "CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS": "3",
    }

    for entry in reg:
        slug = entry["profile"]
        pid = entry["id"]
        agent_file = cc_agents / f"{slug}.md"
        assert agent_file.is_file(), f"Expected verbatim slug filename {agent_file}"
        txt = agent_file.read_text(encoding="utf-8")
        fm = txt.split("---", 2)[1]
        m_tools = re.search(r"^tools:\s*(.+)$", fm, re.MULTILINE)
        assert m_tools is not None
        tools = {t.strip() for t in m_tools.group(1).split(",")}
        assert {"Read", "Glob", "Grep", "Edit", "Write", "Bash", "Agent"}.issubset(tools)
        if pid == "XYN-03":
            assert {"WebFetch", "WebSearch"}.issubset(tools)
        else:
            assert "WebFetch" not in tools
            assert "WebSearch" not in tools


@pytest.mark.parametrize(
    "injected",
    [
        "Alias: Quinella",
        "Relay Voice Protocol untuk Telegram",
        "## Workspace Access Policy",
        "## GitHub Tool Routing",
        "## Interfaces",
        "## Media Output (Image Generation)",
        "Hermes Kanban is the only task ledger",
    ],
)
def test_hermes_only_leak_detector_catches_injected_tokens(injected: str):
    errs = verify_portable.check_non_hermes_leaks(f"Clean intro\n{injected}\n", "dist/claude-code/CLAUDE.md")
    assert errs, f"Expected Hermes-leak error for {injected!r}"
