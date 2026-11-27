"""Unit tests for 21-persona completeness, identity uniqueness, and schema integrity."""
from __future__ import annotations

import json
import pathlib
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
PERSONAS_DIR = ROOT / "personas"

ALL_21_PROFILES = [
    "01_xyn_ritsuka-orchestrator", "02_xyn_yukari-requirements", "03_xyn_fuyuka-researcher", "04_xyn_miori-designer", "05_xyn_kanade-backend",
    "06_xyn_kotone-api", "07_xyn_hibiki-frontend", "08_xyn_tamaki-database", "09_xyn_kotoha-ai", "10_xyn_ritsuko-devops",
    "11_xyn_tsumugi-integrator", "12_xyn_mayu-debugger", "13_xyn_rinne-tester", "14_xyn_reika-auditor", "15_xyn_sae-security",
    "16_xyn_kaname-release", "17_xyn_fumika-documenter", "18_xyn_yuzuki-context", "19_xyn_kiyora-cleanup", "20_xyn_ayumi-mobile",
    "21_xyn_suzune-performance",
]


def test_registry_has_exact_21_unique_personas():
    reg_file = PERSONAS_DIR / "registry.json"
    assert reg_file.is_file(), "registry.json must exist in personas/"
    data = json.loads(reg_file.read_text(encoding="utf-8"))
    assert isinstance(data, list)
    assert len(data) == 21

    ids = [p["id"] for p in data]
    codes = [p["code"] for p in data]
    profiles = [p["profile"] for p in data]

    assert len(ids) == len(set(ids)), "Persona IDs must be unique"
    assert len(codes) == len(set(codes)), "Persona codes must be unique"
    assert len(profiles) == len(set(profiles)), "Persona profiles must be unique"
    assert sorted(profiles) == sorted(ALL_21_PROFILES)


@pytest.mark.parametrize("profile", ALL_21_PROFILES)
def test_each_persona_has_canonical_files(profile: str):
    p_dir = PERSONAS_DIR / profile
    assert p_dir.is_dir()

    soul = p_dir / "SOUL.md"
    style = p_dir / "STYLE.md"
    role = p_dir / "ROLE.md"
    meta = p_dir / "PERSONA.json"

    assert soul.is_file() and soul.stat().st_size > 50
    assert style.is_file() and style.stat().st_size > 50
    assert role.is_file() and role.stat().st_size > 50
    assert meta.is_file() and meta.stat().st_size > 50

    p_data = json.loads(meta.read_text(encoding="utf-8"))
    assert p_data["profile"] == profile
    assert "role" in p_data
    assert "display_name" in p_data
    assert "semantic_signals" in p_data
    assert "first" in p_data["semantic_signals"]
    assert "distrust" in p_data["semantic_signals"]
