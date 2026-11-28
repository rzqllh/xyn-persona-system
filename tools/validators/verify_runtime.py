"""Lean Runtime Completeness, Budget, and Leak Validator (Phase B5 / B-c / B-d).

Stdlib-only validator verifying:
- compile_runtime.py --check (21/21 emitted + exact Module 1-9 headings B-a)
- Every skill named in runtime.json is backed by a Layer 2 rubric in persona.runtime.md
- Size budgets: specialists <= 2,000 tokens; Ritsuka split <= 4,000 tokens (bytes/3.5 & bytes/3.0)
- Zero leakage of forbidden tokens (LOADOUT_, Visual Bible, Visual DNA, Module 3/5/6/7/8, dropped M4, Hermes-only)
"""
from __future__ import annotations

import json
import math
import pathlib
import re
import sys
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.generators import compile_runtime

PERSONAS_DIR = ROOT / "personas"
BIBLE_DIR = ROOT / "docs" / "bible"
HERMES_EXT = ROOT / "adapters" / "hermes" / "main" / "RITSUKA-HERMES-EXTENSIONS.md"

SPECIALIST_TOKEN_BUDGET = 2000
RITSUKA_TOKEN_BUDGET = 4000

FORBIDDEN_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("LOADOUT_", re.compile(r"LOADOUT_")),
    ("Visual Bible", re.compile(r"Visual\s+Bible", re.IGNORECASE)),
    ("Visual DNA", re.compile(r"Visual\s+DNA", re.IGNORECASE)),
    ("Module 3/5/6/7/8 heading", re.compile(r"^##\s*MODULE\s+[35678]\b", re.IGNORECASE | re.MULTILINE)),
    ("Dropped Module 4 label", re.compile(r"(?:Vocal Timbre|Non-Verbal Audio|Voice Actor Reference)")),
    ("Hermes-only directive", re.compile(r"(?:Quinella|Hermes Kanban|hermes profile list|Telegram)", re.IGNORECASE)),
]

REQUIRED_RUNTIME_JSON_KEYS = {
    "id",
    "slug",
    "handle",
    "number",
    "display_name",
    "aliases",
    "role",
    "pipeline_stage",
    "chain",
    "authority_tier",
    "veto_or_block_scope",
    "model_tier",
    "capabilities_decision",
    "capabilities",
    "capabilities_unspecified",
    "delegation",
    "skills",
    "evidence_tools",
    "fallback_rule",
    "reviewers",
    "reviewers_status",
}


def measure_text(text: str) -> dict[str, int]:
    b = len(text.encode("utf-8"))
    c = len(text)
    return {
        "bytes": b,
        "chars": c,
        "est_3_5": math.ceil(b / 3.5),
        "est_3_0": math.ceil(b / 3.0),
    }


def check_leaks(text: str, label: str) -> list[str]:
    errs: list[str] = []
    for name, pat in FORBIDDEN_PATTERNS:
        m = pat.search(text)
        if m:
            errs.append(f"{label}: leaked forbidden content [{name}] ({m.group(0)!r})")
    return errs


def validate_runtime(
    root: pathlib.Path = ROOT,
    run_compile_check: bool = True,
) -> tuple[list[str], list[dict[str, Any]]]:
    errors: list[str] = []
    rows: list[dict[str, Any]] = []

    pdir = root / "personas"
    bdir = root / "docs" / "bible"
    hermes_ext = root / "adapters" / "hermes" / "main" / "RITSUKA-HERMES-EXTENSIONS.md"

    if run_compile_check and root == ROOT:
        # Enforce B-a exact headings + 0 drift against bible
        if compile_runtime.main(["--check"]) != 0:
            errors.append("compile_runtime.py --check failed (drift or invalid bible headings)")

    if not (bdir / "SOURCE.md").is_file():
        errors.append("Missing docs/bible/SOURCE.md")
    if not hermes_ext.is_file():
        errors.append("Missing adapters/hermes/main/RITSUKA-HERMES-EXTENSIONS.md")

    reg_path = pdir / "registry.json"
    if not reg_path.is_file():
        return [f"Missing {reg_path}"], rows
    registry = json.loads(reg_path.read_text(encoding="utf-8"))
    if len(registry) != 21:
        errors.append(f"Expected 21 personas in registry.json, found {len(registry)}")

    for reg in registry:
        slug = reg["profile"]
        pid = reg["id"]
        rt_md_path = pdir / slug / "persona.runtime.md"
        rt_json_path = pdir / slug / "runtime.json"

        if not rt_md_path.is_file():
            errors.append(f"Missing {rt_md_path.relative_to(root)}")
            continue
        if not rt_json_path.is_file():
            errors.append(f"Missing {rt_json_path.relative_to(root)}")
            continue

        md_text = rt_md_path.read_text(encoding="utf-8")
        try:
            rj = json.loads(rt_json_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in {rt_json_path.relative_to(root)}: {exc}")
            continue

        missing_keys = REQUIRED_RUNTIME_JSON_KEYS - set(rj.keys())
        if missing_keys:
            errors.append(f"{slug}/runtime.json missing keys: {sorted(missing_keys)}")
        if rj.get("authority_tier") not in {"hard_veto", "domain_block", "none"}:
            errors.append(f"{slug}/runtime.json invalid authority_tier: {rj.get('authority_tier')}")
        if rj.get("model_tier") not in {"reasoning_high", "coder_standard", "fast_local", "UNSPECIFIED"}:
            errors.append(f"{slug}/runtime.json invalid model_tier: {rj.get('model_tier')}")
        if pid in rj.get("reviewers", []):
            errors.append(f"{slug}/runtime.json self-review violation: {pid} in reviewers")
        if rj.get("reviewers_status") not in {"CANONICAL", "PROVISIONAL"}:
            errors.append(f"{slug}/runtime.json invalid reviewers_status: {rj.get('reviewers_status')}")
        if pid == "XYN-14" and rj.get("reviewers_status") != "PROVISIONAL":
            errors.append(f"{slug}/runtime.json XYN-14 reviewers_status must be PROVISIONAL (D-5)")

        # D-3 executor capability contract validation
        caps = rj.get("capabilities", [])
        expected_net = "net:docs_only" if pid == "XYN-03" else "net:none"
        for req_cap in ("fs.read", "fs.write:<project-root>/**", "shell:test_only", expected_net, "spawn_subagent"):
            if req_cap not in caps:
                errors.append(f"{slug}/runtime.json missing required capability: {req_cap}")
        forbidden_net = "net:none" if pid == "XYN-03" else "net:docs_only"
        if forbidden_net in caps:
            errors.append(f"{slug}/runtime.json unexpected net capability: {forbidden_net}")
        controller = pid == "XYN-01"
        expected_delegation = {
            "max_children": 3 if controller else 1,
            "max_child_depth": 2,
            "consumes_support_slot": not controller,
            "checker_assigned_by": "XYN-01",
        }
        if rj.get("delegation") != expected_delegation:
            errors.append(f"{slug}/runtime.json delegation must be {expected_delegation}")
        handle = reg["first_name"].lower()
        if reg.get("handle") != handle or rj.get("handle") != handle:
            errors.append(f"{slug}/runtime.json or registry handle differs from canonical {handle}")
        aliases = reg.get("legacy_aliases", [])
        if not {slug, f"{pid.lower()}-{reg['code']}", reg["code"]}.issubset(aliases):
            errors.append(f"{slug}/registry.json missing historical alias")

        # Skill fallback check: every named external skill must have a non-empty Layer 2 rubric section
        skills_obj = rj.get("skills", {})
        named_skills = (
            list(skills_obj.get("universal", []))
            + list(skills_obj.get("core", []))
            + [x["skill"] for x in skills_obj.get("on_demand", []) if isinstance(x, dict)]
        )
        rubric_match = re.search(
            r"Upstream Built-in Operational Rubric.*?\n((?:\s+\d+\.\s+.+\n?)+)",
            md_text,
        )
        if named_skills and (not rubric_match or not rubric_match.group(1).strip()):
            errors.append(f"{slug}/persona.runtime.md missing Layer 2 rubric for skills {named_skills}")

        # Leak checks (B-c)
        errors.extend(check_leaks(md_text, f"{slug}/persona.runtime.md"))
        errors.extend(check_leaks(json.dumps(rj, ensure_ascii=False), f"{slug}/runtime.json"))

        # Budget checks
        m = measure_text(md_text)
        budget = RITSUKA_TOKEN_BUDGET if pid == "XYN-01" else SPECIALIST_TOKEN_BUDGET
        ok = m["est_3_5"] <= budget and m["est_3_0"] <= budget
        if not ok:
            errors.append(
                f"{slug}/persona.runtime.md exceeds {budget} token budget: "
                f"est_3.5={m['est_3_5']}, est_3.0={m['est_3_0']} ({m['bytes']}B)"
            )
        rows.append({"label": f"{slug}/persona.runtime.md", "budget": budget, "ok": ok, **m})

    # Ritsuka split checks
    r_dir = pdir / "01_xyn_ritsuka-orchestrator"
    rp_path = r_dir / "ritsuka.persona.md"
    xc_path = r_dir / "xyn-orchestrate.contract.md"
    if not rp_path.is_file() or not xc_path.is_file():
        errors.append("Missing Ritsuka split artifact(s): ritsuka.persona.md / xyn-orchestrate.contract.md")
    else:
        rp_text = rp_path.read_text(encoding="utf-8")
        xc_text = xc_path.read_text(encoding="utf-8")
        errors.extend(check_leaks(rp_text, "01_xyn_ritsuka-orchestrator/ritsuka.persona.md"))
        errors.extend(check_leaks(xc_text, "01_xyn_ritsuka-orchestrator/xyn-orchestrate.contract.md"))
        m_rp = measure_text(rp_text)
        m_xc = measure_text(xc_text)
        m_comb = measure_text(rp_text + "\n" + xc_text)
        ok_comb = m_comb["est_3_5"] <= RITSUKA_TOKEN_BUDGET and m_comb["est_3_0"] <= RITSUKA_TOKEN_BUDGET
        if not ok_comb:
            errors.append(
                f"Ritsuka split exceeds {RITSUKA_TOKEN_BUDGET} token budget: "
                f"est_3.5={m_comb['est_3_5']}, est_3.0={m_comb['est_3_0']} ({m_comb['bytes']}B)"
            )
        rows.append({"label": "01/ritsuka.persona.md", "budget": RITSUKA_TOKEN_BUDGET, "ok": True, **m_rp})
        rows.append({"label": "01/xyn-orchestrate.contract.md", "budget": RITSUKA_TOKEN_BUDGET, "ok": True, **m_xc})
        rows.append({"label": "01/SPLIT_COMBINED", "budget": RITSUKA_TOKEN_BUDGET, "ok": ok_comb, **m_comb})

    return errors, rows


def main(argv: list[str] | None = None) -> int:
    errors, rows = validate_runtime()
    print(f"{'Artifact':48s} {'Bytes':>6s} {'Chars':>6s} {'Tok/3.5':>8s} {'Tok/3.0':>8s} {'Budget':>7s} {'OK'}")
    for r in rows:
        print(
            f"{r['label']:48s} {r['bytes']:6d} {r['chars']:6d} "
            f"{r['est_3_5']:8d} {r['est_3_0']:8d} {r['budget']:7d} {'PASS' if r['ok'] else 'FAIL'}"
        )
    if errors:
        print(f"\nRUNTIME VALIDATION FAILED ({len(errors)} errors):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print(f"\nRUNTIME VALIDATION PASSED: {len(rows)} entries verified (21/21 personas + Ritsuka split), 0 leaks, all within budget.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
