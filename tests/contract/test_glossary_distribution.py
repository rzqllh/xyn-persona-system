"""Contract test verifying canonical docs/GLOSSARY.md and multi-target adapter parity."""
from __future__ import annotations

import pathlib

from xyn.competencies import TARGETS

ROOT = pathlib.Path(__file__).resolve().parents[2]
CANONICAL_GLOSSARY = ROOT / "docs" / "GLOSSARY.md"


def test_canonical_glossary_contains_required_rules():
    assert CANONICAL_GLOSSARY.is_file()
    text = CANONICAL_GLOSSARY.read_text(encoding="utf-8")
    for required in (
        "Action-Object Pairing",
        "nyalahin",
        "idupin",
        "nyalain",
        "Network vs. Filesystem Disambiguation",
        "http://localhost:<port>",
        "Anti-Unsolicited Lecture",
    ):
        assert required in text


def test_glossary_distributed_with_exact_parity_across_targets():
    expected = CANONICAL_GLOSSARY.read_text(encoding="utf-8")
    for target in TARGETS:
        dist_glossary = ROOT / "dist" / target / "GLOSSARY.md"
        assert dist_glossary.is_file(), f"Missing GLOSSARY.md in dist/{target}"
        assert dist_glossary.read_text(encoding="utf-8").removeprefix("<!-- xyn-managed -->\n") == expected
    for adapter_rel in (
        "adapters/hermes/main/GLOSSARY.md",
        "adapters/codex/GLOSSARY.md",
        "adapters/antigravity-cli/GLOSSARY.md",
        "adapters/antigravity-ide/GLOSSARY.md",
    ):
        adapter_glossary = ROOT / adapter_rel
        assert adapter_glossary.is_file(), f"Missing {adapter_rel}"
        assert adapter_glossary.read_text(encoding="utf-8").removeprefix("<!-- xyn-managed -->\n") == expected


def test_runtime_entrypoints_reference_glossary_and_single_file_embeds_rules():
    entrypoints = (
        "dist/agents-md/AGENTS.md",
        "dist/agents-md/.agents/skills/xyn/SKILL.md",
        "dist/agents-md/.agents/rules/xyn-governance.md",
        "dist/codex/AGENTS.md",
        "dist/codex/skills/xyn/SKILL.md",
        "dist/claude-code/CLAUDE.md",
        "dist/claude-code/.claude/skills/xyn/SKILL.md",
        "dist/gemini-cli/GEMINI.md",
        "dist/gemini-cli/XYN.md",
        "dist/gemini-cli/skills/xyn/SKILL.md",
        "dist/antigravity-cli/skills/xyn/SKILL.md",
        "dist/antigravity-ide/rules/xyn-governance.md",
        "dist/antigravity-ide/skills/xyn/SKILL.md",
        "dist/hermes/profiles/01_xyn_ritsuka-orchestrator/ROLE.md",
        "adapters/antigravity-cli/skills/xyn/SKILL.md",
        "adapters/antigravity-ide/rules/xyn-governance.md",
        "adapters/antigravity-ide/skills/xyn/SKILL.md",
        "adapters/hermes/profiles/01_xyn_ritsuka-orchestrator/ROLE.md",
    )
    for rel in entrypoints:
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "GLOSSARY.md" in text, f"Entrypoint {rel} does not reference GLOSSARY.md"

    single_file = (ROOT / "dist/single-file/XYN.md").read_text(encoding="utf-8")
    for token in ("GLOSSARY.md", "Action-Object Pairing", "Network vs. Filesystem", "Anti-Unsolicited Lecture"):
        assert token in single_file, f"dist/single-file/XYN.md missing embedded glossary token: {token}"
