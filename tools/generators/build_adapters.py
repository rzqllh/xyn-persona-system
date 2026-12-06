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
import posixpath
import re
import sys
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[2]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))

from xyn.competencies import RESOURCE_DIR, TARGETS, bundle_entry
from xyn.state import InstallError, checked_path

PERSONAS_DIR = ROOT / "personas"
RITSUKA_SLUG = "01_xyn_ritsuka-orchestrator"
HERMES_EXT_PATH = ROOT / "adapters" / "hermes" / "main" / "RITSUKA-HERMES-EXTENSIONS.md"

CLAUDE_TOOL_MAP: dict[str, list[str]] = {
    "fs.read": ["Read", "Glob", "Grep"],
    "fs.write:<project-root>/**": ["Edit", "Write"],
    "shell:test_only": ["Bash"],
    "net:docs_only": ["WebFetch", "WebSearch"],
    "net:none": [],
    "spawn_subagent": ["Agent"],
}

AGY_REFERENCE_FILES = ("PROCEDURE.md", "RUNTIME.md", "runtime.json")
STALE_AGY_SKILL_FILES = ("SKILL.md", "RUNTIME.md", "runtime.json", "SOUL.md", "STYLE.md", "ROLE.md")
GLOSSARY_DIRECTIVE = (
    "Follow `GLOSSARY.md` for colloquial Indonesian dev intent "
    "(`nyalain`/`idupin`/`nyalahin`/`gas` + launcher = RUN/START, "
    "`alamat`/`url`/`port` = network URL `http://localhost:<port>`, anti-unsolicited lecture)."
)
SINGLE_FILE_GLOSSARY = "\n".join(
    [
        "## Colloquial Dev Intent (`GLOSSARY.md`)",
        "- **Action-Object Pairing:** Executable/launcher (`.bat`, `.sh`, `.cmd`, `run.py`, `server`) + `nyalain`/`idupin`/`nyalahin`/`gas` = **RUN/START**, never audit/review unless explicitly asked.",
        "- **Network vs. Filesystem:** `alamat`, `url`, `port` in app/server context = network address (`http://localhost:<port>`), not OS path.",
        "- **Anti-Unsolicited Lecture:** Execute or report process state first; do not lecture on script portability/Docker/guards when only asked to run.",
    ]
)


class BuildError(RuntimeError):
    """Raised when required Phase B runtime inputs are missing or malformed."""


def _extract_verdict_tokens(persona_runtime_md: str) -> list[str]:
    _, _, rubric = persona_runtime_md.partition("XYN Built-in Operational Rubric")
    if not rubric:
        return []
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
    glossary_path = root / "docs" / "GLOSSARY.md"
    for req in (rp_path, xc_path, hermes_ext_path, glossary_path):
        if not req.is_file():
            raise BuildError(f"Missing required runtime artifact: {req}")

    ritsuka_persona = rp_path.read_text(encoding="utf-8").strip()
    xyn_contract = xc_path.read_text(encoding="utf-8").strip()
    front_door = xyn_contract.partition("## XYN Front Door\n")[2].partition("\n## ")[0].strip()
    if not front_door:
        raise BuildError(f"Missing XYN Front Door section: {xc_path}")
    hermes_ext = hermes_ext_path.read_text(encoding="utf-8").strip()
    glossary_doc = glossary_path.read_text(encoding="utf-8").strip() + "\n"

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
                "competency_files": _load_competency_files(pdir / slug / "competencies", slug),
                "upstream_files": _collect_runtime_upstream_files(root, pdir / slug / "competencies"),
            }
        )

    return {
        "records": records,
        "ritsuka_persona": ritsuka_persona,
        "xyn_contract": xyn_contract,
        "front_door": front_door,
        "hermes_ext": hermes_ext,
        "glossary_doc": glossary_doc,
    }


def _load_competency_files(directory: pathlib.Path, slug: str) -> dict[str, bytes]:
    """Load only authored local competency resources for deterministic packaging."""
    if directory.resolve() != directory.absolute() or not directory.is_dir():
        raise BuildError(f"Invalid competency directory under {slug}")
    files: dict[str, bytes] = {}
    for path in sorted(directory.rglob("*")):
        parts = path.relative_to(directory).parts
        if "__pycache__" in parts or parts[:1] == ("upstream",):
            continue
        relative = path.relative_to(directory).as_posix()
        try:
            checked_path(directory.absolute(), relative)
            if not path.is_dir():
                files[relative] = path.read_bytes()
        except (InstallError, OSError) as exc:
            raise BuildError(f"Invalid competency resource: {path}: {exc}") from exc
    try:
        entry = files.get("SKILL.md", b"").decode("utf-8")
    except UnicodeError as exc:
        raise BuildError(f"Competency entry under {slug} must be UTF-8 text") from exc
    if not entry.strip():
        raise BuildError(f"Competency resources under {slug} require a nonempty SKILL.md")
    return files


UPSTREAM_REF_PATTERN = re.compile(r"(?:\.\./)*upstream/(skills|sources|licenses)/([^\s`\])>,;|]+)")
SKILL_NAME_PATTERN = re.compile(r"\b(?:skills/)?([a-z0-9][a-z0-9-]{1,80})/")
MARKDOWN_LINK_PATTERN = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
SKILL_RESOURCE_PATTERN = re.compile(r"(?:references|reference|data|scripts|templates|assets)/[A-Za-z0-9_.@/+-]+")


def _collect_runtime_upstream_files(root: pathlib.Path, competency_dir: pathlib.Path) -> dict[str, bytes]:
    """Return only upstream files needed by local competency instructions and linked method files."""
    manifest_path = root / "upstream" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    central_upstream = root / "upstream"
    dependencies: set[str] = set()
    skill_names: set[str] = set()

    for path in sorted(competency_dir.rglob("*")):
        relative_parts = path.relative_to(competency_dir).parts
        if not path.is_file() or relative_parts[0] in {"upstream", "__pycache__"} or path.name == "PROVENANCE.md":
            continue
        if path.suffix.lower() not in {".md", ".py", ".json", ".yaml", ".yml"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeError as exc:
            raise BuildError(f"Competency reference must be UTF-8: {path}") from exc
        for match in UPSTREAM_REF_PATTERN.finditer(text):
            tree, resource = match.groups()
            resource = resource.lstrip('./')
            while resource and resource[-1] in ".,;:)]":
                resource = resource[:-1]
            if "<" in resource or ">" in resource:
                continue
            if resource.endswith("/references/"):
                continue
            dependencies.add(f"{tree}/{resource}")
        for skill_name in SKILL_NAME_PATTERN.findall(text):
            if skill_name in manifest.get("skills", {}):
                skill_names.add(skill_name)

    for skill_name in skill_names:
        dependencies.add(f"skills/{skill_name}/SKILL.md")

    selected: dict[str, bytes] = {}
    pending = sorted(dependencies)
    while pending:
        relative = pending.pop()
        relative_path = pathlib.PurePosixPath(relative)
        if relative_path.is_absolute() or ".." in relative_path.parts:
            continue
        source = central_upstream.joinpath(*relative_path.parts)
        if source.is_dir():
            if relative_path.parts[:1] == ("skills",) and "references" not in relative_path.parts:
                skill_entry = relative_path / "SKILL.md"
                pending.append(skill_entry.as_posix())
            elif relative_path.parts[:1] == ("skills",) and relative_path.parts[-1:] == ("references",):
                pending.extend(
                    child.relative_to(central_upstream).as_posix()
                    for child in sorted(source.rglob("*.md"))
                    if child.is_file()
                )
            continue
        if not source.is_file():
            if relative.endswith("/"):
                continue
            raise BuildError(f"Missing referenced upstream runtime resource: {relative}")
        if relative in selected:
            continue
        content = source.read_bytes()
        if relative == "skills/impeccable/SKILL.md":
            text = content.decode("utf-8")
            lines = text.splitlines()
            lines = [
                "**Detector hooks:** This optional integration is host-specific and is not included in the portable competency."
                if line.startswith("**Hooks:**") else line
                for line in lines
            ]
            content = ("\n".join(lines) + "\n").encode("utf-8")
        selected[relative] = content

        if source.suffix.lower() == ".md":
            text = content.decode("utf-8")
            skill_root = relative_path.parts[:2] if relative_path.parts[:1] == ("skills",) else ()
            if skill_root:
                for resource_path in SKILL_RESOURCE_PATTERN.findall(text):
                    if resource_path.endswith("reference/hooks.md"):
                        continue
                    resolved = posixpath.normpath(posixpath.join("/".join(skill_root), resource_path))
                    while resolved and resolved[-1] in ".,;:)]":
                        resolved = resolved[:-1]
                    if resolved.startswith("/".join(skill_root) + "/"):
                        target = central_upstream.joinpath(*pathlib.PurePosixPath(resolved).parts)
                        if target.is_file():
                            pending.append(resolved)
            for link in MARKDOWN_LINK_PATTERN.findall(text):
                link_path = link.split("#", 1)[0].split("?", 1)[0]
                if not link_path or "://" in link_path or link_path.startswith(("#", "/")):
                    continue
                resolved = posixpath.normpath(posixpath.join(posixpath.dirname(relative), link_path))
                if skill_root and resolved.startswith("/".join(skill_root) + "/"):
                    if resolved.endswith("/reference/hooks.md"):
                        continue
                    target = central_upstream.joinpath(*pathlib.PurePosixPath(resolved).parts)
                    if target.is_file():
                        pending.append(resolved)

        if relative_path.parts[:1] == ("skills",) and len(relative_path.parts) >= 2:
            skill_entry = manifest.get("skills", {}).get(relative_path.parts[1], {})
            source_id = skill_entry.get("source")
            source_record = manifest.get("sources", {}).get(source_id, {})
            for license_name in source_record.get("attribution", []):
                license_path = f"licenses/{source_id}/{license_name}"
                if (central_upstream / license_path).is_file():
                    pending.append(license_path)

    return selected


def _runtime_contract_footer(rt: dict[str, Any]) -> str:
    caps = ", ".join(f"`{c}`" for c in rt["capabilities"])
    revs = ", ".join(f"`{r}`" for r in rt["reviewers"])
    rev_status = rt["reviewers_status"]
    delegation = (
        "Dispatch up to one lead and two support specialists per wave, including assistants. Use depth 2 maximum."
        if rt["id"] == "XYN-01"
        else "Request one assistant at depth 2 only if Ritsuka can reserve a support slot in this wave. Assistants cannot delegate. Ritsuka assigns an independent checker and all editors become makers for the artifact."
    )
    return "\n".join(
        [
            "## Runtime Contract Summary",
            f"- **ID / Slug:** `{rt['id']}` / `{rt['slug']}` (handle: `{rt['handle']}`)",
            f"- **Authority Tier:** `{rt['authority_tier']}` — {rt['veto_or_block_scope']}",
            f"- **Model Tier:** `{rt['model_tier']}`",
            f"- **Capabilities ({rt['capabilities_decision']}):** {caps}",
            f"- **Dispatch:** {delegation}",
            f"- **Independent Reviewers ({rev_status}):** {revs} (self-review prohibited)",
        ]
    )


def _competency_hint(rec: dict[str, Any], target: str | None = None) -> str:
    if not rec["competency_files"]:
        return "Use the XYN operational rubric included in the role."
    entry = (
        bundle_entry(target, rec["rt_json"]["id"]) if target
        else f"personas/{rec['slug']}/competencies/SKILL.md"
    )
    return (
        f"Read the XYN competency entry at {entry} from the "
        f"{'installation root (project, user home, or explicit sandbox)' if target else 'repository root'}. "
        "Open only the task-relevant resources linked from that entry, relative to its directory. "
        "Apply the XYN governance and permission rules to every action. "
        "If required local resources or host features are unavailable, report the affected capability."
    )


def _body_for_persona(
    rec: dict[str, Any], inputs: dict[str, Any], target: str | None = None, *,
    include_hermes_ext: bool = False,
) -> str:
    rt = rec["rt_json"]
    parts = [f"## Native Local Competency\n\n{_competency_hint(rec, target)}"]
    if rt["id"] == "XYN-01":
        parts.extend([inputs["ritsuka_persona"], inputs["xyn_contract"], _runtime_contract_footer(rt)])
        parts.append("## Internal Dispatch Roster\n\n" + "\n".join(_roster_lines(inputs["records"])))
        if include_hermes_ext:
            parts.append(inputs["hermes_ext"])
    else:
        parts.extend([rec["rt_md"], _runtime_contract_footer(rt)])
    return "\n\n".join(parts).rstrip() + "\n"


def _net_cap_value(caps: list[str]) -> str:
    if "net:docs_only" in caps:
        return "net:docs_only"
    if "net:full" in caps:
        return "net:full"
    return "net:none"


def _roster_lines(records: list[dict[str, Any]]) -> list[str]:
    return [
        f"- `{rec['rt_json']['handle']}` / `{rec['rt_json']['id']}` → `{rec['slug']}` ({rec['rt_json']['role']})"
        for rec in records
    ]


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
            "`config.toml` declares `sandbox_mode = \"workspace-write\"` and `[agents] max_concurrent_threads_per_session = 3, max_depth = 2`. The depth setting applies to the V1 runtime. "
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
            "`.claude/agents/<slug>.md` maps capabilities into frontmatter `tools:` (`Agent` on every persona; `WebFetch, WebSearch` only on `XYN-03`). "
            "`.claude/settings.json` declares native depth and, from Claude Code v2.1.217, a concurrency cap for ordinary `Agent` calls. Ultracode and agent resume are outside that concurrency cap. Per-specialist scope and cardinality rely on governance, so all 5 capabilities are **ADVISORY**."
        ),
        "gemini-cli": (
            "`GEMINI.md`, `XYN.md` and the `xyn` skill supply prompt context. No native per-persona tool allowlist is observed, so all 5 capabilities are **ADVISORY**."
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
        "- `spawn_subagent` — Ritsuka dispatches up to 1 lead + 2 support per wave. Each specialist may request one depth-2 assistant using a support slot. Assistants cannot delegate.",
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
            why = "Native depth/concurrency settings declared; per-specialist restrictions advisory"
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


def build_single_file_xyn_md(inputs: dict[str, Any], target: str = "single-file") -> str:
    records = inputs["records"]
    roster_lines = [
        f"- `{r['rt_json']['handle']}` / `{r['rt_json']['id']}` — {r['reg']['role']} [{r['rt_json']['authority_tier']}]"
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
                (
                    f"Native competency: {bundle_entry(target, rt['id'])}"
                    if rec["competency_files"] else "Native competency entry unavailable."
                ),
            ]
        )
        cards.append(card)

    sections = [
        "<!-- xyn-generated: tools/generators/build_adapters.py -->",
        "# XYN Portable System Prompt (Single-File)",
        "Capabilities: All capabilities are ADVISORY in single-file mode (chat-only / no enforced harness tool sandbox). See `CAPABILITIES.md`.",
        "For native competency, use the files beside this prompt. A chat-only host needs the relevant entry and resources attached explicitly before it can use them.",
        _competency_hint(records[0], target),
        inputs["ritsuka_persona"],
        inputs["xyn_contract"],
        SINGLE_FILE_GLOSSARY,
        "## Roster (21 Personas)\n" + "\n".join(roster_lines),
        "## Specialist Stance Cards (20 Specialists)\n\n" + "\n\n".join(cards),
    ]
    return "\n\n".join(sections).rstrip() + "\n"


def _build_agents_md_doc(inputs: dict[str, Any], agents_path: str, target: str) -> str:
    lines = [
        "<!-- xyn-generated: tools/generators/build_adapters.py -->",
        "# XYN Multi-Agent Governance (`AGENTS.md`)",
        "",
        f"Ritsuka (`ritsuka`, `XYN-01`) receives every request through `.agents/skills/xyn/SKILL.md`. Internal specialist definitions live under `{agents_path}`.",
        _competency_hint(inputs["records"][0], target),
        GLOSSARY_DIRECTIVE,
        "",
        inputs["xyn_contract"],
        "",
        "## Persona Inventory (21 Personas)",
        "| ID | Handle | Internal profile | Role | Authority Tier | Reviewers |",
        "|---|---|---|---|---|---|",
    ]
    for rec in inputs["records"]:
        rt = rec["rt_json"]
        revs = ", ".join(rt["reviewers"])
        if rt["reviewers_status"] == "PROVISIONAL":
            revs += " (PROVISIONAL)"
        lines.append(
            f"| `{rt['id']}` | `{rt['handle']}` | `{rt['slug']}` | {rt['role']} | `{rt['authority_tier']}` | `{revs}` |"
        )
    return "\n".join(lines).rstrip() + "\n"


def _build_portable_xyn_skill(inputs: dict[str, Any], entry_hint: str, target: str | None = None) -> str:
    return "\n".join(
        [
            "---",
            "name: xyn",
            "description: Route xyn task, named specialist, review, or status requests through Ritsuka (XYN-01) for tiered dispatch, independent verification, and evidence-based reporting.",
            "---",
            "",
            "# XYN",
            "",
            inputs["front_door"],
            "",
            entry_hint,
            _competency_hint(inputs["records"][0], target),
            GLOSSARY_DIRECTIVE,
            "Dispatch with the selected persona's XYN competency entry. Use references only as required by the task.",
            "Dispatch at most one lead and two support specialists per wave. Each specialist may request one depth-2 assistant using a support slot. Assistants cannot delegate. Ritsuka assigns an independent checker outside artifact authorship.",
            "Ritsuka reads the specialists' technical handoffs, explains results to the owner, and issues `PASS-to-Handler`, `BOUNCE`, or `DECISION-REQUEST` only after checking the evidence.",
            "",
            "## Internal Dispatch Roster",
            *_roster_lines(inputs["records"]),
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


def _build_hermes_role_md(rec: dict[str, Any], target: str | None = None) -> str:
    rt = rec["rt_json"]
    skills = rt["skills"]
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
            "## Native Local Competency",
            _competency_hint(rec, target),
            *( [GLOSSARY_DIRECTIVE] if rt["id"] == "XYN-01" else [] ),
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


def collect_expected_files(root: pathlib.Path = ROOT) -> dict[pathlib.Path, str | bytes]:
    """Build all portable dist/<target>/ and in-repo adapter outputs deterministically."""
    inputs = _load_inputs(root)
    records = inputs["records"]
    out: dict[pathlib.Path, str | bytes] = {}

    single_xyn_md = build_single_file_xyn_md(inputs)
    gov_rule_doc = "\n".join(
        [
            "<!-- xyn-generated: tools/generators/build_adapters.py -->",
            "# XYN Governance Rules",
            "",
            GLOSSARY_DIRECTIVE,
            "",
            inputs["xyn_contract"],
            "",
        ]
    )

    # 1. single-file
    out[pathlib.Path("dist/single-file/XYN.md")] = single_xyn_md
    out[pathlib.Path("dist/single-file/CAPABILITIES.md")] = render_capabilities_md("single-file", records)

    # 2. agents-md
    out[pathlib.Path("dist/agents-md/AGENTS.md")] = _build_agents_md_doc(inputs, ".agents/agents/<slug>.md", "agents-md")
    out[pathlib.Path("dist/agents-md/.agents/rules/xyn-governance.md")] = gov_rule_doc
    out[pathlib.Path("dist/agents-md/.agents/skills/xyn/SKILL.md")] = _build_portable_xyn_skill(
        inputs, "Use the Ritsuka contract in `AGENTS.md` and the internal definitions in `.agents/agents/<slug>.md`.", "agents-md"
    )
    out[pathlib.Path("dist/agents-md/CAPABILITIES.md")] = render_capabilities_md("agents-md", records)

    # 3. codex config & top files
    codex_config = "\n".join(
        [
            "# xyn-generated: tools/generators/build_adapters.py",
            'project_doc_fallback_filenames = ["AGENTS.md"]',
            'sandbox_mode = "workspace-write"',
            "",
            "[agents]",
            "max_concurrent_threads_per_session = 3",
            "max_depth = 2",
            'default_subagent_reasoning_effort = "high"',
            "",
        ]
    )
    for base in (pathlib.Path("adapters/codex"), pathlib.Path(".codex"), pathlib.Path("dist/codex")):
        out[base / "config.toml"] = codex_config
    out[pathlib.Path("dist/codex/AGENTS.md")] = _build_agents_md_doc(inputs, ".codex/agents/<slug>.toml", "codex")
    out[pathlib.Path("dist/codex/skills/xyn/SKILL.md")] = _build_portable_xyn_skill(
        inputs, "Use the Ritsuka contract in `AGENTS.md` and registered roles in `.codex/agents/<slug>.toml`.", "codex"
    )
    out[pathlib.Path("dist/codex/CAPABILITIES.md")] = render_capabilities_md("codex", records)

    # 4. antigravity-cli skill and internal references (agents below)
    for base in (pathlib.Path("adapters/antigravity-cli"), pathlib.Path("dist/antigravity-cli")):
        out[base / "skills/xyn/SKILL.md"] = _build_portable_xyn_skill(
            inputs,
            "Use the registered profiles in `.agents/agents/<slug>.md`. The skill-relative `references/persona-<slug>/PROCEDURE.md` describes the internal procedure and points to its runtime files.",
            "antigravity-cli" if base.parts[0] == "dist" else None,
        )
    out[pathlib.Path("dist/antigravity-cli/CAPABILITIES.md")] = render_capabilities_md("antigravity-cli", records)

    # 5. antigravity-ide
    ide_readme_lines = [
        "<!-- xyn-generated: tools/generators/build_adapters.py -->",
        "# Antigravity IDE Adapter",
        "",
        "Portable governance rules and 21-persona inventory generated from bible runtime files.",
        "",
        "## Personas (21)",
        "| ID | Handle / internal profile | Role | Authority Tier |",
        "|---|---|---|---|",
    ]
    for rec in records:
        rt = rec["rt_json"]
        ide_readme_lines.append(
            f"| `{rt['id']}` | `{rt['handle']}` / `{rt['slug']}` | {rt['role']} | `{rt['authority_tier']}` |"
        )
    ide_readme = "\n".join(ide_readme_lines).rstrip() + "\n"
    for base in (pathlib.Path("adapters/antigravity-ide"), pathlib.Path("dist/antigravity-ide")):
        out[base / "README.md"] = ide_readme
        out[base / "rules/xyn-governance.md"] = gov_rule_doc
        out[base / "skills/xyn/SKILL.md"] = _build_portable_xyn_skill(
            inputs,
            "Read the portable contract in `.agents/rules/xyn-governance.md`. Verify native dispatch availability in this host before claiming independent execution.",
            "antigravity-ide" if base.parts[0] == "dist" else None,
        )
    out[pathlib.Path("dist/antigravity-ide/CAPABILITIES.md")] = render_capabilities_md("antigravity-ide", records)

    # 6. hermes extensions + CAPABILITIES
    out[pathlib.Path("dist/hermes/main/RITSUKA-HERMES-EXTENSIONS.md")] = inputs["hermes_ext"] + "\n"
    out[pathlib.Path("dist/hermes/CAPABILITIES.md")] = render_capabilities_md("hermes", records)

    # 7. claude-code top files
    claude_md_lines = [
        "<!-- xyn-generated: tools/generators/build_adapters.py -->",
        "# XYN Claude Code Adapter",
        "",
        "Route every task through **Ritsuka (`ritsuka`, `XYN-01`)** via `.claude/skills/xyn/SKILL.md`.",
        "",
        "- Subagent definitions: `.claude/agents/<slug>.md` (21 personas, verbatim `slug` filenames)",
        "- Capabilities & honest status matrix: `CAPABILITIES.md`",
        f"- {GLOSSARY_DIRECTIVE}",
        "- Governance contract: Stage 0 (Yukari AC + Yuzuki ADR check) -> Build Chains -> Stage 2 verification (Rinne -> Sae -> Reika) -> Stage 4 Final Gate (`PASS-to-Handler`, `BOUNCE`, `DECISION-REQUEST`).",
        "",
        "## Agent Roster",
    ]
    for rec in records:
        rt = rec["rt_json"]
        claude_md_lines.append(
            f"- `{rt['handle']}` / `{rt['id']}` → `.claude/agents/{rt['slug']}.md` ({rt['role']}, `{rt['authority_tier']}`)"
        )
    out[pathlib.Path("dist/claude-code/CLAUDE.md")] = "\n".join(claude_md_lines).rstrip() + "\n"
    out[pathlib.Path("dist/claude-code/.claude/skills/xyn/SKILL.md")] = _build_portable_xyn_skill(
        inputs, "Start in Ritsuka's role and dispatch internally using `.claude/agents/<slug>.md`.", "claude-code"
    )
    claude_settings = {
        "env": {
            "CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH": "2",
            "CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS": "3",
        }
    }
    out[pathlib.Path("dist/claude-code/.claude/settings.json")] = json.dumps(claude_settings, indent=2) + "\n"
    out[pathlib.Path("dist/claude-code/CAPABILITIES.md")] = render_capabilities_md("claude-code", records)

    # 8. gemini-cli
    gemini_md = "\n".join(
        [
            "<!-- xyn-generated: tools/generators/build_adapters.py -->",
            "# XYN Gemini CLI Adapter",
            "",
            "Start at **Ritsuka (`ritsuka`, `XYN-01`)** through the `xyn` skill and the portable contract below.",
            "All tool capabilities in Gemini CLI default to `ADVISORY` — see `CAPABILITIES.md`.",
            GLOSSARY_DIRECTIVE,
            "",
            "@./XYN.md",
            "",
        ]
    )
    out[pathlib.Path("dist/gemini-cli/GEMINI.md")] = gemini_md
    out[pathlib.Path("dist/gemini-cli/XYN.md")] = build_single_file_xyn_md(inputs, "gemini-cli")
    out[pathlib.Path("dist/gemini-cli/skills/xyn/SKILL.md")] = _build_portable_xyn_skill(
        inputs, "Read the Ritsuka contract and specialist stance cards in `XYN.md` linked from `GEMINI.md`.", "gemini-cli"
    )
    out[pathlib.Path("dist/gemini-cli/CAPABILITIES.md")] = render_capabilities_md("gemini-cli", records)

    # Ecosystem GLOSSARY.md distribution across all 8 portable targets and runtime adapters
    glossary_doc = inputs["glossary_doc"]
    for target in TARGETS:
        out[pathlib.Path("dist", target, "GLOSSARY.md")] = glossary_doc
    for adapter_dir in (
        pathlib.Path("adapters/hermes/main"),
        pathlib.Path("adapters/codex"),
        pathlib.Path("adapters/antigravity-cli"),
        pathlib.Path("adapters/antigravity-ide"),
    ):
        out[adapter_dir / "GLOSSARY.md"] = glossary_doc

    # Per-persona outputs across targets
    for rec in records:
        rt = rec["rt_json"]
        reg = rec["reg"]
        slug = rt["slug"]
        pid = rt["id"]
        neutral_body = _body_for_persona(rec, inputs)

        for target in TARGETS:
            resources = pathlib.Path("dist", target, RESOURCE_DIR, target, pid)
            for relative, content in rec["competency_files"].items():
                out[resources / relative] = content
            for relative, content in rec["upstream_files"].items():
                out[resources / "upstream" / relative] = content

        # agents-md per persona
        out[pathlib.Path("dist/agents-md/.agents/agents") / f"{slug}.md"] = _body_for_persona(rec, inputs, "agents-md")

        # codex per persona
        codex_desc = (
            f"{rt['display_name']} ({pid}) — {rt['role']}. "
            f"Stage: {rt['pipeline_stage']}. Authority: {rt['authority_tier']}. "
            "Real dispatch and independent verification required."
        )
        toml_fields = (
            "name = "
            + json.dumps(slug)
            + "\ndescription = "
            + json.dumps(codex_desc, ensure_ascii=False)
            + "\ndeveloper_instructions = "
        )
        toml_txt = toml_fields + json.dumps(neutral_body, ensure_ascii=False) + "\n"
        out[pathlib.Path("adapters/codex/agents") / f"{slug}.toml"] = toml_txt
        out[pathlib.Path(".codex/agents") / f"{slug}.toml"] = toml_txt
        out[pathlib.Path("dist/codex/agents") / f"{slug}.toml"] = (
            toml_fields + json.dumps(_body_for_persona(rec, inputs, "codex"), ensure_ascii=False) + "\n"
        )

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
        agy_dist_body = _body_for_persona(rec, inputs, "antigravity-cli")
        out[pathlib.Path("dist/antigravity-cli/agents") / f"{slug}.md"] = agy_frontmatter + "\n\n" + agy_dist_body

        # Internal Antigravity reference material, outside stand-alone skill discovery.
        sig = reg["semantic_signals"]
        procedure_md = "\n".join(
            [
                f"# {rt['display_name']} ({pid}) — Runtime Procedure",
                "Use this procedure during internal dispatch. Verify independent execution with a runtime trace.",
                "Read `RUNTIME.md` in this directory for operational rules, the competency entry, and permission boundaries.",
                "",
                "## Procedure",
                "1. Verify task scope, inputs, and workspace boundaries (`fs.write:<project-root>/**`, `shell:test_only`).",
                "2. Confirm domain accountability; bounce out-of-domain tasks back to Ritsuka (`XYN-01`).",
                "3. Apply the native XYN competency and select only the resources needed for the task.",
                "4. Distinguish `Observed`, `Inference`, `Proposal`, and `Unknown`; attach reproducible evidence refs.",
                "5. Submit to independent verification (`reviewers`: " + ", ".join(rt["reviewers"]) + ").",
                "",
                "## Semantic Anchors",
                f"- **First attention:** {sig['first']}",
                f"- **Distrust:** {sig['distrust']}",
                "",
            ]
        )
        for skill_root in (
            pathlib.Path("adapters/antigravity-cli/skills/xyn/references") / f"persona-{slug}",
            pathlib.Path("dist/antigravity-cli/skills/xyn/references") / f"persona-{slug}",
        ):
            out[skill_root / "PROCEDURE.md"] = procedure_md
            out[skill_root / "RUNTIME.md"] = agy_dist_body if skill_root.parts[0] == "dist" else neutral_body
            out[skill_root / "runtime.json"] = rec["rt_json_raw"]

        # hermes profiles (adapters/ + dist/hermes/)
        hermes_style = _build_hermes_style_md(rec)
        for h_base in (
            pathlib.Path("adapters/hermes/profiles") / slug,
            pathlib.Path("dist/hermes/profiles") / slug,
        ):
            target = "hermes" if h_base.parts[0] == "dist" else None
            out[h_base / "SOUL.md"] = _body_for_persona(rec, inputs, target, include_hermes_ext=True)
            out[h_base / "ROLE.md"] = _build_hermes_role_md(rec, target)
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
        out[pathlib.Path("dist/claude-code/.claude/agents") / f"{slug}.md"] = (
            claude_fm + "\n\n" + _body_for_persona(rec, inputs, "claude-code")
        )

    # Embed safe ownership markers without adding anything at installation time.
    for path, body in out.items():
        if path.parts[0] != "dist" or isinstance(body, bytes):
            continue
        if path.suffix == ".md" and not body.startswith("---\n"):
            out[path] = "<!-- xyn-managed -->\n" + body
        elif path.suffix == ".toml":
            out[path] = "# xyn-managed\n" + body

    return out


def stale_agy_skill_files(root: pathlib.Path):
    registry = json.loads((root / "personas" / "registry.json").read_text(encoding="utf-8"))
    wrapper_names = sorted(f"persona-{entry['profile']}" for entry in registry)
    for target_root in (root / "adapters", root / "dist"):
        base = target_root / "antigravity-cli" / "skills"
        for name in wrapper_names:
            wrapper = base / name
            if wrapper.resolve() != base.absolute() / name:
                continue
            for stale_name in STALE_AGY_SKILL_FILES:
                path = wrapper / stale_name
                if path.is_file():
                    yield path


def stale_competency_outputs(root: pathlib.Path, expected: dict[pathlib.Path, str | bytes]) -> list[str]:
    stale = []
    for target in TARGETS:
        directory = checked_path(root, f"dist/{target}/{RESOURCE_DIR}")
        for path in directory.rglob("*"):
            relative = path.relative_to(root)
            if path.is_symlink() or (path.is_file() and relative not in expected):
                stale.append(relative.as_posix())
    return sorted(stale)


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
        stale_resources = stale_competency_outputs(ROOT, expected)
    except (BuildError, InstallError) as exc:
        print(f"BUILD ERROR: {exc}", file=sys.stderr)
        return 1

    if args.check:
        errors: list[str] = []
        for rel, content in sorted(expected.items(), key=lambda kv: kv[0].as_posix()):
            target = ROOT / rel
            if not target.is_file():
                errors.append(rel.as_posix())
                continue
            actual = target.read_bytes() if isinstance(content, bytes) else target.read_text(encoding="utf-8")
            if actual != content:
                errors.append(rel.as_posix())
        errors.extend(f"STALE_RESOURCE:{path}" for path in stale_resources)
        errors.extend(f"STALE_LEGACY:{stale.relative_to(ROOT).as_posix()}" for stale in stale_agy_skill_files(ROOT))
        if errors:
            print(f"DRIFT: {len(errors)} adapter/build mismatches\n" + "\n".join(errors[:25]), file=sys.stderr)
            return 1
        print(f"VERIFY {len(expected)} deterministic adapters across {len(TARGETS)} targets")
        return 0

    stale_runtime_upstream = [
        path for path in stale_resources
        if "/.xyn-resources/" in f"/{path}/" and "/upstream/" in f"/{path}/"
    ]
    other_stale_resources = sorted(set(stale_resources) - set(stale_runtime_upstream))
    if other_stale_resources:
        print(
            "BUILD ERROR: Review and remove stale competency outputs before rebuilding:\n"
            + "\n".join(other_stale_resources),
            file=sys.stderr,
        )
        return 1

    for relative in stale_runtime_upstream:
        checked_path(ROOT, relative).unlink()

    for rel, content in expected.items():
        target = ROOT / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            target.write_bytes(content)
        else:
            target.write_text(content, encoding="utf-8", newline="\n")

    stale = list(stale_agy_skill_files(ROOT))
    for path in stale:
        path.unlink()
    print(f"BUILT {len(expected)} deterministic adapters across {len(TARGETS)} targets (removed {len(stale)} stale legacy skill files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
