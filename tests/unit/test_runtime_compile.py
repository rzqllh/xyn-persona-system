"""Unit tests for Phase B lean runtime compilation, strict heading gate, and leak guards."""
from __future__ import annotations

import json
import pathlib
import shutil
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.generators import compile_runtime
from tools.validators import verify_runtime


def test_native_runtime_removes_global_skill_governance_but_keeps_domain_rubrics():
    registry = json.loads((ROOT/"personas"/"registry.json").read_text(encoding="utf-8"))
    for entry in registry:
        slug = entry["profile"]
        runtime = (ROOT/"personas"/slug/"persona.runtime.md").read_text(encoding="utf-8")
        for stale in (
            "Layer 1 - Jika Terinstal", "Core External Skills",
            "On-Demand Skills", "External Skills / Rubrics",
        ):
            assert stale not in runtime
        assert "XYN Native Competencies" in runtime
        assert "XYN Built-in Operational Rubric" in runtime
    miori=(ROOT/"personas"/"04_xyn_miori-designer"/"persona.runtime.md").read_text(encoding="utf-8")
    assert "3-Layer Token Architecture" in miori
    assert "Comprehensive Component Contract" in miori
    ritsuka=(ROOT/"personas"/"01_xyn_ritsuka-orchestrator"/"xyn-orchestrate.contract.md").read_text(encoding="utf-8")
    assert "Strict 3-Output Contract" in ritsuka
    codex_miori=(ROOT/"dist"/"codex"/"agents"/"04_xyn_miori-designer.toml").read_text(encoding="utf-8")
    for stale in ("Layer 1 - Jika Terinstal", "Core External Skills", "External Skills / Rubrics"):
        assert stale not in codex_miori
    assert ".xyn-resources/codex/XYN-04/SKILL.md" in codex_miori
    single_file = (ROOT / "dist" / "single-file" / "XYN.md").read_text(encoding="utf-8")
    assert "Verdicts: DESIGN_SPEC" in single_file


def test_runtime_validation_passes_on_repo():
    errors, rows = verify_runtime.validate_runtime(ROOT, run_compile_check=True)
    assert errors == [], f"Unexpected runtime validation errors: {errors}"
    # 21 persona.runtime.md + ritsuka.persona.md + xyn-orchestrate.contract.md + SPLIT_COMBINED
    assert len(rows) == 24
    assert all(r["ok"] for r in rows)


def test_all_21_runtime_files_and_schema_complete():
    registry = json.loads((ROOT / "personas" / "registry.json").read_text(encoding="utf-8"))
    assert len(registry) == 21
    for entry in registry:
        pdir = ROOT / "personas" / entry["profile"]
        rt_md = pdir / "persona.runtime.md"
        rt_json = pdir / "runtime.json"
        assert rt_md.is_file()
        assert rt_json.is_file()
        data = json.loads(rt_json.read_text(encoding="utf-8"))
        assert data["id"] == entry["id"]
        assert data["slug"] == entry["profile"]
        assert data["authority_tier"] in {"hard_veto", "domain_block", "none"}
        assert data["model_tier"] in {"reasoning_high", "coder_standard", "fast_local", "UNSPECIFIED"}
        assert data["id"] not in data["reviewers"]

        # D-1, D-2, D-3, D-4, D-5 (Amendment v1.3)
        assert data["capabilities_decision"] == "OWNER-DECIDED (Amendment v1.3 D-3 + Phase D option a)"
        assert data["capabilities_unspecified"] == []
        caps = set(data["capabilities"])
        assert {"fs.read", "fs.write:<project-root>/**", "shell:test_only", "spawn_subagent"}.issubset(caps)
        controller = entry["id"] == "XYN-01"
        assert data["delegation"] == {
            "max_children": 3 if controller else 1,
            "max_child_depth": 2,
            "consumes_support_slot": not controller,
            "checker_assigned_by": "XYN-01",
        }
        assert data["handle"] == entry["handle"] == entry["first_name"].lower()
        assert {entry["profile"], f"{entry['id'].lower()}-{entry['code']}"}.issubset(entry["legacy_aliases"])
        if controller:
            assert data["model_tier"] == "UNSPECIFIED"
        if entry["id"] == "XYN-03":
            assert "net:docs_only" in caps
            assert "net:none" not in caps
            assert data["model_tier"] == "UNSPECIFIED"
            assert data["skills"]["core"] == ["research", "deep-research", "research-synthesis"]
        else:
            assert "net:none" in caps
            assert "net:docs_only" not in caps
        if entry["id"] == "XYN-04":
            assert data["model_tier"] == "UNSPECIFIED"
        if entry["id"] in {"XYN-13", "XYN-18"}:
            assert data["authority_tier"] == "none"
        if entry["id"] == "XYN-17":
            on_demand_skills = [item["skill"] for item in data["skills"]["on_demand"]]
            assert "Export Docx/PDF" in on_demand_skills
        if entry["id"] == "XYN-14":
            assert data["reviewers"] == ["XYN-15", "XYN-16"]
            assert data["reviewers_status"] == "PROVISIONAL"
        else:
            assert data["reviewers_status"] == "CANONICAL"


def test_ritsuka_split_isolated_from_hermes_and_within_budget():
    rdir = ROOT / "personas" / "01_xyn_ritsuka-orchestrator"
    persona_txt = (rdir / "ritsuka.persona.md").read_text(encoding="utf-8")
    contract_txt = (rdir / "xyn-orchestrate.contract.md").read_text(encoding="utf-8")
    hermes_ext = ROOT / "adapters" / "hermes" / "main" / "RITSUKA-HERMES-EXTENSIONS.md"

    assert hermes_ext.is_file()
    ext_txt = hermes_ext.read_text(encoding="utf-8")
    assert "Quinella" in ext_txt
    assert "Hermes" in ext_txt

    for leaked in ("Quinella", "Telegram", "Hermes Kanban", "hermes profile list", "Visual Bible", "LOADOUT_"):
        assert leaked.lower() not in persona_txt.lower()
        assert leaked.lower() not in contract_txt.lower()

    assert "Stage 0" in contract_txt
    assert "Stage 4" in contract_txt
    assert "PASS-to-Handler" in contract_txt
    assert "BOUNCE" in contract_txt
    assert "DECISION-REQUEST" in contract_txt
    for trigger in ("xyn <task>", "xyn @<firstname> <task>", "xyn review", "xyn status", "xyn --tier <TIER> [@<firstname>] <task>"):
        assert f"`{trigger}`" in contract_txt

    m = verify_runtime.measure_text(persona_txt + "\n" + contract_txt)
    assert m["est_3_5"] <= verify_runtime.RITSUKA_TOKEN_BUDGET
    assert m["est_3_0"] <= verify_runtime.RITSUKA_TOKEN_BUDGET


def test_ba_strict_module_heading_gate_fails_on_mismatch():
    sample = (ROOT / "docs" / "bible" / "xyn-05_kanade_bible.md").read_text(encoding="utf-8")
    # Valid passes
    sections = compile_runtime.parse_bible_modules(sample, "xyn-05_kanade_bible.md")
    assert len(sections) == 9

    # Missing Module 7 heading must fail hard
    missing_m7 = sample.replace("## MODULE 7: RELATIONAL DYNAMICS (Interaksi Karakter)", "## MODULE X: BROKEN")
    with pytest.raises(compile_runtime.CompileError):
        compile_runtime.parse_bible_modules(missing_m7, "broken_missing_m7.md")

    # Swapped order (Module 4 before Module 3) must fail hard
    swapped = sample.replace(
        "## MODULE 3: BEHAVIOR & KINETICS (Sikap & Bahasa Tubuh)",
        "## MODULE 4: VOICE & DIALOGUE ENGINE (Suara & Gaya Bicara)",
        1,
    )
    with pytest.raises(compile_runtime.CompileError):
        compile_runtime.parse_bible_modules(swapped, "broken_swapped.md")


@pytest.mark.parametrize(
    "injected",
    [
        "LOADOUT_1",
        "Referensi ke Visual Bible v0.4",
        "Bagian Visual DNA rambut perak",
        "## MODULE 5: VISUAL DNA (Image Generation Blueprint)",
        "## MODULE 3: BEHAVIOR & KINETICS",
        "Vocal Timbre & Pitch:",
        "Quinella override",
    ],
)
def test_bc_leak_detector_catches_forbidden_content(tmp_path: pathlib.Path, injected: str):
    # Copy lightweight skeleton of personas + bible SOURCE.md + hermes ext into tmp_path
    shutil.copytree(ROOT / "personas", tmp_path / "personas")
    (tmp_path / "docs" / "bible").mkdir(parents=True)
    shutil.copy2(ROOT / "docs" / "bible" / "SOURCE.md", tmp_path / "docs" / "bible" / "SOURCE.md")
    (tmp_path / "adapters" / "hermes" / "main").mkdir(parents=True)
    shutil.copy2(
        ROOT / "adapters" / "hermes" / "main" / "RITSUKA-HERMES-EXTENSIONS.md",
        tmp_path / "adapters" / "hermes" / "main" / "RITSUKA-HERMES-EXTENSIONS.md",
    )

    target = tmp_path / "personas" / "05_xyn_kanade-backend" / "persona.runtime.md"
    target.write_text(target.read_text(encoding="utf-8") + f"\n{injected}\n", encoding="utf-8")

    errors, _ = verify_runtime.validate_runtime(tmp_path, run_compile_check=False)
    assert any("05_xyn_kanade-backend/persona.runtime.md" in e for e in errors), (
        f"Expected leak error for {injected!r}, got: {errors}"
    )
