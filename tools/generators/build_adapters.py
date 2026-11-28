"""XYN Deterministic Portable Build & Adapter Compiler (Phase C-build).

Compiles harness-specific targets and portable distribution bundles directly from
bible-compiled runtime artifacts under personas/<slug>/ (`runtime.json`,
`persona.runtime.md`, Ritsuka split `ritsuka.persona.md` +
`xyn-orchestrate.contract.md`) and `personas/registry.json`.

Exact 8 allowed dist/ targets (Amendment v1.3 §5 C2):
- single-file (`dist/single-file/XYN.md`)
- agents-md (`dist/agents-md/`)
- codex (`dist/codex/`, `adapters/codex/`, `.codex/`)
- antigravity-cli (`dist/antigravity-cli/`, `adapters/antigravity-cli/`, `.agents/agents/`)
- antigravity-ide (`dist/antigravity-ide/`, `adapters/antigravity-ide/`)
- hermes (`dist/hermes/`, `adapters/hermes/profiles/`) — ONLY target receiving RITSUKA-HERMES-EXTENSIONS.md
- claude-code (`dist/claude-code/`)
- gemini-cli (`dist/gemini-cli/`)

Stdlib-only (Python 3.10+). Supports --check (exit 0 if clean, 1 on drift).
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[2]
PERSONAS_DIR = ROOT / "personas"
RITSUKA_SLUG = "01_xyn_ritsuka-orchestrator"
HERMES_EXT_PATH = ROOT / "adapters" / "hermes" / "main" / "RITSUKA-HERMES-EXTENSIONS.md"

TARGETS: tuple[str, ...] = (
    "single-file",
    "agents-md",
    "codex",
    "antigravity-cli",
    "antigravity-ide",
    "hermes",
    "claude-code",
    "gemini-cli",
)

CLAUDE_TOOL_MAP: dict[str, list[str]] = {
    "fs.read": ["Read", "Glob", "Grep"],
    "fs.write:<project-root>/**": ["Edit", "Write"],
    "shell:test_only": ["Bash"],
    "net:docs_only": ["WebFetch", "WebSearch"],
    "net:none": [],
    "spawn_subagent": ["Agent"],
}

STALE_AGY_SKILL_FILES = ("SOUL.md", "STYLE.md", "ROLE.md")


class BuildError(RuntimeError):
    """Raised when required Phase B runtime inputs are missing or malformed."""


def _extract_verdict_tokens(persona_runtime_md: str) -> list[str]:
    if "Upstream Built-in Operational Rubric" not in persona_runtime_md:
        return []
    rubric = persona_runtime_md.split("Upstream Built-in Operational Rubric", 1)[1]
    if "- **Evidence Tools" in rubric:
        rubric = rubric.split("- **Evidence Tools", 1)[0]
    tokens = sorted(
        set(
            re.findall(
                r"\b(?:[A-Z0-9]+_[A-Z0-9_]+|PASS-to-Handler|DECISION-REQUEST|BOUNCE)\b",
                rubric,
            )
        )
    )
    return tokens


def _extract_module_4(persona_runtime_md: str) -> str:
    m = re.search(
        r"(## MODULE 4: VOICE & DIALOGUE ENGINE.*?)(?:\n## MODULE 9:|\Z)",
        persona_runtime_md,
        re.DOTALL,
    )
    return m.group(1).strip() if m else ""


def _load_inputs(root: pathlib.Path = ROOT) -> dict[str, Any]:
    pdir = root / "personas"
    reg_path = pdir / "registry.json"
    if not reg_path.is_file():
        raise BuildError(f"Missing registry: {reg_path}")
    registry = json.loads(reg_path.read_text(encoding="utf-8"))
    if not isinstance(registry, list) or len(registry) != 21:
        raise BuildError(f"Expected 21 registry entries, found {len(registry)}")

    r_dir = pdir / RITSUKA_SLUG
    rp_path = r_dir / "ritsuka.persona.md"
    xc_path = r_dir / "xyn-orchestrate.contract.md"
    hermes_ext_path = root / "adapters" / "hermes" / "main" / "RITSUKA-HERMES-EXTENSIONS.md"
    for req in (rp_path, xc_path, hermes_ext_path):
        if not req.is_file():
            raise BuildError(f"Missing required runtime artifact: {req}")

    ritsuka_persona = rp_path.read_text(encoding="utf-8").strip()
    xyn_contract = xc_path.read_text(encoding="utf-8").strip()
    hermes_ext = hermes_ext_path.read_text(encoding="utf-8").strip()

    records: list[dict[str, Any]] = []
    for reg in registry:
        slug = reg["profile"]
        rt_md_path = pdir / slug / "persona.runtime.md"
        rt_json_path = pdir / slug / "runtime.json"
        if not rt_md_path.is_file() or not rt_json_path.is_file():
            raise BuildError(f"Missing Phase B runtime file(s) under {slug}")
        rt_md = rt_md_path.read_text(encoding="utf-8").strip()
        rt_json_raw = rt_json_path.read_text(encoding="utf-8")
        rt_json = json.loads(rt_json_raw)
        records.append(
            {
                "reg": reg,
                "slug": slug,
                "rt_md": rt_md,
                "rt_json": rt_json,
                "rt_json_raw": rt_json_raw,
                "verdicts": _extract_verdict_tokens(rt_md),
            }
        )

    return {
        "records": records,
        "ritsuka_persona": ritsuka_persona,
        "xyn_contract": xyn_contract,
        "hermes_ext": hermes_ext,
    }


def _runtime_contract_footer(rt: dict[str, Any]) -> str:
    caps = ", ".join(f"`{c}`" for c in rt["capabilities"])
    revs = ", ".join(f"`{r}`" for r in rt["reviewers"])
    rev_status = rt["reviewers_status"]
    return "\n".join(
        [
            "## Runtime Contract Summary",
            f"- **ID / Slug:** `{rt['id']}` / `{rt['slug']}` (handle: `{rt['handle']}`)",
            f"- **Authority Tier:** `{rt['authority_tier']}` — {rt['veto_or_block_scope']}",
            f"- **Model Tier:** `{rt['model_tier']}`",
            f"- **Capabilities ({rt['capabilities_decision']}):** {caps}",
            f"- **Independent Reviewers ({rev_status}):** {revs} (self-review prohibited)",
        ]
    )


def _body_for_persona(rec: dict[str, Any], inputs: dict[str, Any], include_hermes_ext: bool = False) -> str:
    rt = rec["rt_json"]
    if rt["id"] == "XYN-01":
        parts = [inputs["ritsuka_persona"], inputs["xyn_contract"], _runtime_contract_footer(rt)]
        if include_hermes_ext:
            parts.append(inputs["hermes_ext"])
        return "\n\n".join(parts).rstrip() + "\n"
    return "\n\n".join([rec["rt_md"], _runtime_contract_footer(rt)]).rstrip() + "\n"


def _net_cap_value(caps: list[str]) -> str:
    if "net:docs_only" in caps:
        return "net:docs_only"
    if "net:full" in caps:
        return "net:full"
    return "net:none"


def render_capabilities_md(target: str, records: list[dict[str, Any]]) -> str:
    """Render dist/<target>/CAPABILITIES.md (C1 capability vocabulary & honesty statuses)."""
    target_rationale: dict[str, str] = {
        "single-file": (
            "Single-prompt bundle with no filesystem or subprocess runtime harness. "
            "Every capability is **ADVISORY** (prompt instruction only; enforced by host model compliance)."
        ),
        "agents-md": (
            "Harness-neutral `AGENTS.md` + `.agents/` layout. "
            "All 5 capabilities are **ADVISORY** at package level; runtime enforcement depends on the adopting host harness."
        ),
        "codex": (
            "`config.toml` declares `[sandbox] policy = \"workspace-write\"` and `[agents] max_concurrent_threads_per_session = 3, max_depth = 2`. "
            "Because native Codex CLI execution of per-persona globs, `shell:test_only`, network filters, and spawn rules is not live-tested in this repo, all 5 capabilities are marked **ADVISORY**."
        ),
        "antigravity-cli": (
            "Agent frontmatter declares `commandExecutionPolicy: sandbox` and `mainAgent`/`subagent` flags "
            "(CLI refusal of direct specialist launches is tested in `test_antigravity_negative_suite.py`). "
            "Per-persona `<project-root>/**` write bounds, `shell:test_only`, `net:*`, and nested spawning remain **ADVISORY**."
        ),
        "antigravity-ide": (
            "Static Markdown rule guidance (`rules/xyn-governance.md`). IDE GUI runtime enforcement is `NOT_VERIFIED`; all 5 capabilities are **ADVISORY**."
        ),
        "hermes": (
            "Standalone Markdown profiles (`SOUL.md`, `ROLE.md`, `STYLE.md`, `runtime.json`) do not natively restrict tools and are **ADVISORY** for fs/shell/net "
            "(while guarded `xyn_bridge.py` runs restrict CLI toolsets via `-t search`). "
            "`spawn_subagent` is **UNSUPPORTED** at profile level (Observed in `xyn_bridge.py`: `native_delegation: false`, uses `DIRECT_PROFILE` one-shot subprocesses)."
        ),
        "claude-code": (
            "`.claude/agents/<slug>.md` maps capabilities into frontmatter `tools:` (`Agent` only on `XYN-01`; `WebFetch, WebSearch` only on `XYN-03`). "
            "Because live Claude Code runtime enforcement is not verified in this repo and `shell:test_only` / `<project-root>/**` are prompt-level, all 5 capabilities are marked **ADVISORY**."
        ),
        "gemini-cli": (
            "`GEMINI.md` + `XYN.md` prompt context only; no native per-persona tool allowlist is observed, so all 5 capabilities are **ADVISORY**."
        ),
    }

    lines = [
        "<!-- xyn-generated: tools/generators/build_adapters.py -->",
        f"# Capability Enforcement Matrix — `{target}`",
        "",
        "## Abstract Capability Vocabulary (C1)",
        "- `fs.read` — read files inside workspace",
        "- `fs.write:<glob>` — write scope (Owner D-3: `<project-root>/**`)",
        "- `shell:<none|test_only|full>` — shell execution scope (Owner D-3: `test_only`)",
        "- `net:<none|docs_only|full>` — outbound network scope (Owner D-3 + Module 9: `docs_only` on `XYN-03`, `none` otherwise)",
        "- `spawn_subagent` — subagent delegation authority (`XYN-01` only)",
        "",
        "## Enforcement Statuses",
        "- `ENFORCED` — native runtime enforcement Observed in config/docs or verified by test",
        "- `ADVISORY` — prompt/instruction guidance or static declaration without verified native enforcement",
        "- `UNSUPPORTED` — target runtime cannot enforce or perform this capability natively",
        "",
        f"## Target Rationale (`{target}`)",
        target_rationale[target],
        "",
        "## Per-Persona Matrix (21 Personas)",
        "| ID & Slug | fs.read | fs.write | shell | net | spawn_subagent | Rationale |",
        "|---|---|---|---|---|---|---|",
    ]

    for rec in records:
        rt = rec["rt_json"]
        pid = rt["id"]
        slug = rt["slug"]
        caps = rt["capabilities"]
        net_val = _net_cap_value(caps)
        spawn_val = "spawn_subagent" if "spawn_subagent" in caps else "spawn_subagent:none"

        if target == "hermes":
            s_spawn = "UNSUPPORTED"
            why = "Markdown profile advisory; bridge uses `DIRECT_PROFILE` (`native_delegation: false`)"
        elif target == "single-file":
            s_spawn = "ADVISORY"
            why = "Single prompt only; no host tool sandbox"
        elif target == "claude-code":
            s_spawn = "ADVISORY"
            why = "Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified"
        elif target == "codex":
            s_spawn = "ADVISORY"
            why = "`config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified"
        elif target == "antigravity-cli":
            s_spawn = "ADVISORY"
            why = "Frontmatter `sandbox` + `mainAgent`/`subagent` flags; per-glob/shell/net unverified"
        elif target == "antigravity-ide":
            s_spawn = "ADVISORY"
            why = "Markdown governance rules; IDE GUI runtime `NOT_VERIFIED`"
        elif target == "agents-md":
            s_spawn = "ADVISORY"
            why = "Portable `AGENTS.md` guidance; depends on host harness"
        else:
            s_spawn = "ADVISORY"
            why = "Prompt-level guidance in `GEMINI.md` / `XYN.md`"

        row = (
            f"| `{pid}` (`{slug}`) "
            f"| ADVISORY (`fs.read`) "
            f"| ADVISORY (`fs.write:<project-root>/**`) "
            f"| ADVISORY (`shell:test_only`) "
            f"| ADVISORY (`{net_val}`) "
            f"| {s_spawn} (`{spawn_val}`) "
            f"| {why} |"
        )
        lines.append(row)

    return "\n".join(lines).rstrip() + "\n"


def build_single_file_xyn_md(inputs: dict[str, Any]) -> str:
    records = inputs["records"]
    roster_lines = [
        f"- `{r['rt_json']['id']}` {r['reg']['first_name']} (`{r['slug']}`) — {r['reg']['role']} [{r['rt_json']['authority_tier']}]"
        for r in records
    ]

    cards: list[str] = []
    for rec in records:
        rt = rec["rt_json"]
        if rt["id"] == "XYN-01":
            continue
        reg = rec["reg"]
        sig = reg["semantic_signals"]
        vc = reg["voice_calibration"]
        forb = "; ".join(rt["skills"]["forbidden"])
        verdicts = ", ".join(rec["verdicts"]) if rec["verdicts"] else "PASS, FAIL, BLOCKED"
        card = "\n".join(
            [
                f"### {reg['first_name']} ({rt['id']}) — {reg['role']} [{rt['authority_tier']}]",
                f"Stance: {sig['stance']}",
                f"First: {sig['first']}",
                f"Distrust: {sig['distrust']}",
                f"Voice: \"{vc['open']}\"",
                f"Forbidden: {forb}",
                f"Verdicts: {verdicts}",
            ]
        )
        cards.append(card)

    sections = [
        "<!-- xyn-generated: tools/generators/build_adapters.py -->",
        "# XYN Portable System Prompt (Single-File)",
        "Capabilities: All capabilities are ADVISORY in single-file mode (chat-only / no enforced harness tool sandbox). See `CAPABILITIES.md`.",
        inputs["ritsuka_persona"],
        inputs["xyn_contract"],
        "## Roster (21 Personas)\n" + "\n".join(roster_lines),
        "## Specialist Stance Cards (20 Specialists)\n\n" + "\n\n".join(cards),
    ]
    return "\n\n".join(sections).rstrip() + "\n"


def _build_agents_md_doc(inputs: dict[str, Any]) -> str:
    lines = [
        "<!-- xyn-generated: tools/generators/build_adapters.py -->",
        "# XYN Multi-Agent Governance (`AGENTS.md`)",
        "",
        "Everything routes through **Ritsuka (`01_xyn_ritsuka-orchestrator`)**. Specialist files live under `.agents/agents/<slug>.md`; governance rules under `.agents/rules/xyn-governance.md`; portable skill entry under `.agents/skills/xyn/SKILL.md`.",
        "",
        inputs["xyn_contract"],
        "",
        "## Persona Inventory (21 Personas)",
        "| ID | Name | Slug | Role | Authority Tier | Reviewers |",
        "|---|---|---|---|---|---|",
    ]
    for rec in inputs["records"]:
        rt = rec["rt_json"]
        revs = ", ".join(rt["reviewers"])
        if rt["reviewers_status"] == "PROVISIONAL":
            revs += " (PROVISIONAL)"
        lines.append(
            f"| `{rt['id']}` | {rt['display_name']} | `{rt['slug']}` | {rt['role']} | `{rt['authority_tier']}` | `{revs}` |"
        )
    return "\n".join(lines).rstrip() + "\n"


def _build_portable_xyn_skill(harness_label: str, agents_hint: str) -> str:
    return "\n".join(
        [
            "---",
            "name: xyn",
            "description: XYN Academy orchestrated engineering entrypoint. Routes requests through Ritsuka (XYN-01) using 3-Tier DAG routing, Build Chains, independent Stage 2 verification, and 3-Output Gate contracts.",
            "---",
            "",
            f"# XYN Orchestration Skill ({harness_label})",
            "",
            "1. Always start at **Ritsuka (`01_xyn_ritsuka-orchestrator`)** — never bypass governance gates or self-review.",
            "2. Select tier (`TIER_1_PATCH`, `TIER_2_FEATURE`, `TIER_3_RELEASE`) and dispatch specialist Build Chains within bounds (max 1 lead + 2 support specialists per wave, depth <= 2, maker != checker).",
            f"3. Load specialist runtime definitions from `{agents_hint}` using verbatim `slug` filenames.",
            "4. Enforce Layer 2 built-in operational rubrics inside each specialist runtime if external skills are not installed.",
            "5. Terminate Stage 4 Final Gate with ONLY `PASS-to-Handler`, `BOUNCE`, or `DECISION-REQUEST` backed by verified evidence.",
            "",
        ]
    )


def _claude_tools_for(caps: list[str]) -> str:
    tools: list[str] = []
    for cap in caps:
        for t in CLAUDE_TOOL_MAP.get(cap, []):
            if t not in tools:
                tools.append(t)
    return ", ".join(tools)


def _build_hermes_role_md(rt: dict[str, Any]) -> str:
    skills = rt["skills"]
    on_demand = (
        ", ".join(f"`{x['skill']}` ({x['trigger']})" for x in skills["on_demand"])
        if skills["on_demand"]
        else "None"
    )
    return "\n".join(
        [
            f"<!-- xyn-generated: tools/generators/build_adapters.py; source: personas/{rt['slug']}/runtime.json -->",
            f"# Role Contract — {rt['display_name']} ({rt['id']})",
            "",
            f"- **id:** `{rt['id']}`",
            f"- **slug:** `{rt['slug']}`",
            f"- **handle:** `{rt['handle']}`",
            f"- **role:** {rt['role']}",
            f"- **pipeline_stage:** {rt['pipeline_stage']}",
            f"- **chain:** {rt['chain']}",
            f"- **authority_tier:** `{rt['authority_tier']}` — {rt['veto_or_block_scope']}",
            f"- **model_tier:** `{rt['model_tier']}`",
            f"- **capabilities ({rt['capabilities_decision']}):** {', '.join(f'`{c}`' for c in rt['capabilities'])}",
            f"- **reviewers ({rt['reviewers_status']}):** {', '.join(f'`{r}`' for r in rt['reviewers'])}",
            "",
            "## Skills",
            f"- **universal:** {', '.join(f'`{s}`' for s in skills['universal'])}",
            f"- **core:** {', '.join(f'`{s}`' for s in skills['core']) or 'None'}",
            f"- **on_demand:** {on_demand}",
            f"- **forbidden:** {', '.join(skills['forbidden'])}",
            "",
            "## Evidence & Fallback",
            f"- **tools:** {', '.join(rt['evidence_tools']['tools'])}",
            f"- **fallback:** {rt['evidence_tools']['fallback']}",
            f"- **rule:** {rt['fallback_rule']}",
            "",
        ]
    )


def _build_hermes_style_md(rec: dict[str, Any]) -> str:
    rt = rec["rt_json"]
    reg = rec["reg"]
    m4 = _extract_module_4(rec["rt_md"])
    vc = reg["voice_calibration"]
    return "\n".join(
        [
            f"<!-- xyn-generated: tools/generators/build_adapters.py; source: personas/{rt['slug']}/persona.runtime.md -->",
            f"# {rt['display_name']} ({rt['id']}) — Voice & Style",
            "",
            m4,
            "",
            "## Voice Calibration Anchors",
            f"- **Open:** \"{vc['open']}\"",
            f"- **Challenge:** \"{vc['challenge']}\"",
            f"- **Unknown:** \"{vc['unknown']}\"",
            f"- **Repair:** \"{vc['repair']}\"",
            "",
        ]
    )


def collect_expected_files(root: pathlib.Path = ROOT) -> dict[pathlib.Path, str]:
    """Build all portable dist/<target>/ and in-repo adapter outputs deterministically."""
    inputs = _load_inputs(root)
    records = inputs["records"]
    out: dict[pathlib.Path, str] = {}

    single_xyn_md = build_single_file_xyn_md(inputs)
    agents_md_doc = _build_agents_md_doc(inputs)
    gov_rule_doc = "\n".join(
        [
            "<!-- xyn-generated: tools/generators/build_adapters.py -->",
            "# XYN Governance Rules",
            "",
            inputs["xyn_contract"],
            "",
        ]
    )

    # 1. single-file
    out[pathlib.Path("dist/single-file/XYN.md")] = single_xyn_md
    out[pathlib.Path("dist/single-file/CAPABILITIES.md")] = render_capabilities_md("single-file", records)

    # 2. agents-md
    out[pathlib.Path("dist/agents-md/AGENTS.md")] = agents_md_doc
    out[pathlib.Path("dist/agents-md/.agents/rules/xyn-governance.md")] = gov_rule_doc
    out[pathlib.Path("dist/agents-md/.agents/skills/xyn/SKILL.md")] = _build_portable_xyn_skill(
        "AGENTS.md", ".agents/agents/<slug>.md"
    )
    out[pathlib.Path("dist/agents-md/CAPABILITIES.md")] = render_capabilities_md("agents-md", records)

    # 3. codex config & top files
    codex_config = "\n".join(
        [
            "# xyn-generated: tools/generators/build_adapters.py",
            'project_doc_fallback_filenames = ["AGENTS.md"]',
            "",
            "[agents]",
            "max_concurrent_threads_per_session = 3",
            "max_depth = 2",
            'default_subagent_reasoning_effort = "high"',
            "",
            "[sandbox]",
            'policy = "workspace-write"',
            "",
        ]
    )
    for base in (pathlib.Path("adapters/codex"), pathlib.Path(".codex"), pathlib.Path("dist/codex")):
        out[base / "config.toml"] = codex_config
    out[pathlib.Path("dist/codex/AGENTS.md")] = agents_md_doc
    out[pathlib.Path("dist/codex/CAPABILITIES.md")] = render_capabilities_md("codex", records)

    # 4. antigravity-cli CAPABILITIES.md (agents & skills per-persona below)
    out[pathlib.Path("dist/antigravity-cli/CAPABILITIES.md")] = render_capabilities_md("antigravity-cli", records)

    # 5. antigravity-ide
    ide_readme_lines = [
        "<!-- xyn-generated: tools/generators/build_adapters.py -->",
        "# Antigravity IDE Adapter",
        "",
        "Portable governance rules and 21-persona inventory generated from bible runtime files.",
        "",
        "## Personas (21)",
        "| ID | Slug | Role | Authority Tier |",
        "|---|---|---|---|",
    ]
    for rec in records:
        rt = rec["rt_json"]
        ide_readme_lines.append(
            f"| `{rt['id']}` | `{rt['slug']}` ({rt['display_name']}) | {rt['role']} | `{rt['authority_tier']}` |"
        )
    ide_readme = "\n".join(ide_readme_lines).rstrip() + "\n"
    for base in (pathlib.Path("adapters/antigravity-ide"), pathlib.Path("dist/antigravity-ide")):
        out[base / "README.md"] = ide_readme
        out[base / "rules/xyn-governance.md"] = gov_rule_doc
    out[pathlib.Path("dist/antigravity-ide/CAPABILITIES.md")] = render_capabilities_md("antigravity-ide", records)

    # 6. hermes extensions + CAPABILITIES
    out[pathlib.Path("dist/hermes/main/RITSUKA-HERMES-EXTENSIONS.md")] = inputs["hermes_ext"] + "\n"
    out[pathlib.Path("dist/hermes/CAPABILITIES.md")] = render_capabilities_md("hermes", records)

    # 7. claude-code top files
    claude_md_lines = [
        "<!-- xyn-generated: tools/generators/build_adapters.py -->",
        "# XYN Claude Code Adapter",
        "",
        "Single front door: route every task through **Ritsuka (`01_xyn_ritsuka-orchestrator`)** via `.claude/skills/xyn/SKILL.md`.",
        "",
        "- Subagent definitions: `.claude/agents/<slug>.md` (21 personas, verbatim `slug` filenames)",
        "- Capabilities & honest status matrix: `CAPABILITIES.md`",
        "- Governance contract: Stage 0 (Yukari AC + Yuzuki ADR check) -> Build Chains -> Stage 2 verification (Rinne -> Sae -> Reika) -> Stage 4 Final Gate (`PASS-to-Handler`, `BOUNCE`, `DECISION-REQUEST`).",
        "",
        "## Agent Roster",
    ]
    for rec in records:
        rt = rec["rt_json"]
        claude_md_lines.append(
            f"- `.claude/agents/{rt['slug']}.md` — `{rt['id']}` {rt['display_name']} ({rt['role']}, `{rt['authority_tier']}`)"
        )
    out[pathlib.Path("dist/claude-code/CLAUDE.md")] = "\n".join(claude_md_lines).rstrip() + "\n"
    out[pathlib.Path("dist/claude-code/.claude/skills/xyn/SKILL.md")] = _build_portable_xyn_skill(
        "Claude Code", ".claude/agents/<slug>.md"
    )
    out[pathlib.Path("dist/claude-code/CAPABILITIES.md")] = render_capabilities_md("claude-code", records)

    # 8. gemini-cli
    gemini_md = "\n".join(
        [
            "<!-- xyn-generated: tools/generators/build_adapters.py -->",
            "# XYN Gemini CLI Adapter",
            "",
            "Single entry point: start at **Ritsuka (`01_xyn_ritsuka-orchestrator`)** using the full portable specification below.",
            "All tool capabilities in Gemini CLI default to `ADVISORY` — see `CAPABILITIES.md`.",
            "",
            "@./XYN.md",
            "",
        ]
    )
    out[pathlib.Path("dist/gemini-cli/GEMINI.md")] = gemini_md
    out[pathlib.Path("dist/gemini-cli/XYN.md")] = single_xyn_md
    out[pathlib.Path("dist/gemini-cli/CAPABILITIES.md")] = render_capabilities_md("gemini-cli", records)

    # Per-persona outputs across targets
    for rec in records:
        rt = rec["rt_json"]
        reg = rec["reg"]
        slug = rt["slug"]
        pid = rt["id"]
        neutral_body = _body_for_persona(rec, inputs, include_hermes_ext=False)
        hermes_body = _body_for_persona(rec, inputs, include_hermes_ext=True)

        # agents-md per persona
        out[pathlib.Path("dist/agents-md/.agents/agents") / f"{slug}.md"] = neutral_body

        # codex per persona
        codex_desc = (
            f"{rt['display_name']} ({pid}) — {rt['role']}. "
            f"Stage: {rt['pipeline_stage']}. Authority: {rt['authority_tier']}. "
            "Real dispatch and independent verification required."
        )
        toml_txt = (
            "name = "
            + json.dumps(slug)
            + "\ndescription = "
            + json.dumps(codex_desc, ensure_ascii=False)
            + "\ndeveloper_instructions = "
            + json.dumps(neutral_body, ensure_ascii=False)
            + "\n"
        )
        out[pathlib.Path("adapters/codex/agents") / f"{slug}.toml"] = toml_txt
        out[pathlib.Path(".codex/agents") / f"{slug}.toml"] = toml_txt
        out[pathlib.Path("dist/codex/agents") / f"{slug}.toml"] = toml_txt

        # antigravity-cli agent markdown
        is_main = pid == "XYN-01"
        agy_frontmatter = "\n".join(
            [
                "---",
                f"name: {slug}",
                f"description: {rt['display_name']} ({pid}) — {rt['role']}. Route accountable deliverables here; independent verification required.",
                f"mainAgent: {'true' if is_main else 'false'}",
                f"subagent: {'false' if is_main else 'true'}",
                "model: inherit",
                "commandExecutionPolicy: sandbox",
                "---",
            ]
        )
        agy_agent_doc = agy_frontmatter + "\n\n" + neutral_body
        out[pathlib.Path("adapters/antigravity-cli/agents") / f"{slug}.md"] = agy_agent_doc
        out[pathlib.Path(".agents/agents") / f"{slug}.md"] = agy_agent_doc
        out[pathlib.Path("dist/antigravity-cli/agents") / f"{slug}.md"] = agy_agent_doc

        # antigravity-cli skills (RUNTIME.md + runtime.json + SKILL.md — NO legacy SOUL/STYLE/ROLE)
        sig = reg["semantic_signals"]
        clean_role = rt["role"].replace(":", " -").strip()
        skill_md = "\n".join(
            [
                "---",
                f"name: persona-{slug}",
                f"description: Apply {rt['display_name']} ({pid}) runtime contract for {clean_role} tasks under approved workspace scope.",
                "---",
                "",
                f"# {rt['display_name']} ({pid}) — Runtime Procedure",
                "This skill is procedural guidance, not proof of independent execution.",
                "Read `RUNTIME.md` and `runtime.json` in this directory for operational rules, capabilities, and Layer 2 fallback rubrics.",
                "",
                "## Procedure",
                "1. Verify task scope, inputs, and workspace boundaries (`fs.write:<project-root>/**`, `shell:test_only`).",
                "2. Confirm domain accountability; bounce out-of-domain tasks back to Ritsuka (`XYN-01`).",
                "3. Apply Layer 1 external skills if installed, otherwise execute Layer 2 Built-in Operational Rubric.",
                "4. Distinguish `Observed`, `Inference`, `Proposal`, and `Unknown`; attach reproducible evidence refs.",
                "5. Submit to independent verification (`reviewers`: " + ", ".join(rt["reviewers"]) + ").",
                "",
                "## Semantic Anchors",
                f"- **First attention:** {sig['first']}",
                f"- **Distrust:** {sig['distrust']}",
                "",
            ]
        )
        runtime_md_for_skill = (
            (inputs["ritsuka_persona"] + "\n\n" + inputs["xyn_contract"] + "\n")
            if is_main
            else (rec["rt_md"] + "\n")
        )
        for skill_root in (
            pathlib.Path("adapters/antigravity-cli/skills") / f"persona-{slug}",
            pathlib.Path("dist/antigravity-cli/skills") / f"persona-{slug}",
        ):
            out[skill_root / "SKILL.md"] = skill_md
            out[skill_root / "RUNTIME.md"] = runtime_md_for_skill
            out[skill_root / "runtime.json"] = rec["rt_json_raw"]

        # hermes profiles (adapters/ + dist/hermes/)
        hermes_role = _build_hermes_role_md(rt)
        hermes_style = _build_hermes_style_md(rec)
        for h_base in (
            pathlib.Path("adapters/hermes/profiles") / slug,
            pathlib.Path("dist/hermes/profiles") / slug,
        ):
            out[h_base / "SOUL.md"] = hermes_body
            out[h_base / "ROLE.md"] = hermes_role
            out[h_base / "STYLE.md"] = hermes_style
            out[h_base / "runtime.json"] = rec["rt_json_raw"]

        # claude-code subagent (.claude/agents/<slug>.md)
        claude_tools = _claude_tools_for(rt["capabilities"])
        claude_description = (
            f"{rt['display_name']} ({pid}) — {rt['role']}. "
            f"Stage: {rt['pipeline_stage']}. Authority: {rt['authority_tier']}."
        )
        claude_fm = "\n".join(
            [
                "---",
                f"name: {slug}",
                "description: " + json.dumps(claude_description, ensure_ascii=False),
                f"tools: {claude_tools}",
                "---",
            ]
        )
        out[pathlib.Path("dist/claude-code/.claude/agents") / f"{slug}.md"] = claude_fm + "\n\n" + neutral_body

    # Embed safe ownership markers without adding anything at installation time.
    for path, body in out.items():
        if path.parts[0] != "dist":
            continue
        if path.suffix == ".md" and not body.startswith("---\n"):
            out[path] = "<!-- xyn-managed -->\n" + body
        elif path.suffix == ".toml":
            out[path] = "# xyn-managed\n" + body

    return out


def _clean_stale_legacy_skill_files(root: pathlib.Path = ROOT) -> int:
    removed = 0
    for base in (root / "adapters" / "antigravity-cli" / "skills", root / "dist" / "antigravity-cli" / "skills"):
        if not base.is_dir():
            continue
        for persona_dir in base.glob("persona-*"):
            for stale_name in STALE_AGY_SKILL_FILES:
                stale = persona_dir / stale_name
                if stale.is_file():
                    stale.unlink()
                    removed += 1
    return removed


def content_files():
    """Backwards-compatible generator yielding (rel_path, content) tuples."""
    for rel, txt in sorted(collect_expected_files(ROOT).items(), key=lambda kv: kv[0].as_posix()):
        yield rel, txt


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compile portable XYN build targets and adapters from bible runtime.")
    parser.add_argument("--check", action="store_true", help="Verify generated targets without writing.")
    args = parser.parse_args(argv)

    try:
        expected = collect_expected_files(ROOT)
    except BuildError as exc:
        print(f"BUILD ERROR: {exc}", file=sys.stderr)
        return 1

    if args.check:
        errors: list[str] = []
        for rel, txt in sorted(expected.items(), key=lambda kv: kv[0].as_posix()):
            target = ROOT / rel
            if not target.is_file() or target.read_text(encoding="utf-8") != txt:
                errors.append(rel.as_posix())
        # Also detect stale SOUL/STYLE/ROLE inside antigravity-cli skills
        for base in (ROOT / "adapters" / "antigravity-cli" / "skills", ROOT / "dist" / "antigravity-cli" / "skills"):
            if base.is_dir():
                for stale_name in STALE_AGY_SKILL_FILES:
                    for stale in base.glob(f"persona-*/{stale_name}"):
                        errors.append(f"STALE_LEGACY:{stale.relative_to(ROOT).as_posix()}")
        if errors:
            print(f"DRIFT: {len(errors)} adapter/build mismatches\n" + "\n".join(errors[:25]), file=sys.stderr)
            return 1
        print(f"VERIFY {len(expected)} deterministic adapters across {len(TARGETS)} targets")
        return 0

    for rel, txt in expected.items():
        target = ROOT / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(txt, encoding="utf-8", newline="\n")

    removed = _clean_stale_legacy_skill_files(ROOT)
    print(f"BUILT {len(expected)} deterministic adapters across {len(TARGETS)} targets (removed {removed} stale legacy skill files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
