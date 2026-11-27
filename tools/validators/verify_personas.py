"""Persona Completeness and Consistency Validator.

Verifies that all 21 personas exist with complete SOUL.md, STYLE.md, ROLE.md,
and PERSONA.json files, and validates identity uniqueness in personas/registry.json.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
PERSONAS_DIR = ROOT / "personas"

EXPECTED_PERSONAS = [
    "01_xyn_ritsuka-orchestrator",
    "02_xyn_yukari-requirements",
    "03_xyn_fuyuka-researcher",
    "04_xyn_miori-designer",
    "05_xyn_kanade-backend",
    "06_xyn_kotone-api",
    "07_xyn_hibiki-frontend",
    "08_xyn_tamaki-database",
    "09_xyn_kotoha-ai",
    "10_xyn_ritsuko-devops",
    "11_xyn_tsumugi-integrator",
    "12_xyn_mayu-debugger",
    "13_xyn_rinne-tester",
    "14_xyn_reika-auditor",
    "15_xyn_sae-security",
    "16_xyn_kaname-release",
    "17_xyn_fumika-documenter",
    "18_xyn_yuzuki-context",
    "19_xyn_kiyora-cleanup",
    "20_xyn_ayumi-mobile",
    "21_xyn_suzune-performance",
]


def validate_personas() -> list[str]:
    errors = []
    reg_file = PERSONAS_DIR / "registry.json"
    if not reg_file.exists():
        errors.append("Missing personas/registry.json")
        return errors

    try:
        registry = json.loads(reg_file.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"Invalid JSON in registry.json: {exc}")
        return errors

    if not isinstance(registry, list):
        errors.append("registry.json must be a list of persona definitions")
        return errors

    if len(registry) != 21:
        errors.append(f"Expected 21 personas in registry.json, found {len(registry)}")

    ids_seen = set()
    codes_seen = set()
    profiles_seen = set()

    for item in registry:
        pid = item.get("id")
        code = item.get("code")
        profile = item.get("profile")

        if not pid or pid in ids_seen:
            errors.append(f"Duplicate or missing id: {pid}")
        if not code or code in codes_seen:
            errors.append(f"Duplicate or missing code: {code}")
        if not profile or profile in profiles_seen:
            errors.append(f"Duplicate or missing profile: {profile}")

        ids_seen.add(pid)
        codes_seen.add(code)
        profiles_seen.add(profile)

    for expected in EXPECTED_PERSONAS:
        p_dir = PERSONAS_DIR / expected
        if not p_dir.is_dir():
            errors.append(f"Missing persona directory: personas/{expected}")
            continue
        for req in ["SOUL.md", "STYLE.md", "ROLE.md", "PERSONA.json"]:
            f = p_dir / req
            if not f.is_file() or f.stat().st_size == 0:
                errors.append(f"Missing or empty file: personas/{expected}/{req}")

    return errors


def main(argv=None):
    errors = validate_personas()
    if errors:
        print(f"PERSONA VALIDATION FAILED: {len(errors)} errors found:")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("PERSONA VALIDATION PASSED: All 21 canonical personas complete and consistent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
