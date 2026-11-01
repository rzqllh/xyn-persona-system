"""Unit tests for 21-persona completeness, identity uniqueness, and schema integrity."""
from __future__ import annotations

import json
import pathlib
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
PERSONAS_DIR = ROOT / "personas"

ALL_21_PROFILES = [
    "xyn-01-xyn", "xyn-02-req", "xyn-03-res", "xyn-04-des", "xyn-05-be",
    "xyn-06-api", "xyn-07-fe", "xyn-08-db", "xyn-09-ai", "xyn-10-devops",
    "xyn-11-int", "xyn-12-dbg", "xyn-13-test", "xyn-14-aud", "xyn-15-sec",
    "xyn-16-rel", "xyn-17-doc", "xyn-18-ctx", "xyn-19-clean", "xyn-20-mob",
    "xyn-21-perf",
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
