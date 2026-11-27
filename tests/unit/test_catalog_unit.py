"""Unit tests for role catalog and capabilities."""
from __future__ import annotations

from core.governance.catalog import (
    ALL_ROLES,
    CORE_ROLES,
    OPTIONAL_ROLES,
    RoleCatalog,
)


def test_role_catalog_constants():
    assert len(CORE_ROLES) == 18
    assert len(OPTIONAL_ROLES) == 3
    assert len(ALL_ROLES) == 21
    assert "xyn" in CORE_ROLES
    assert "clean" in OPTIONAL_ROLES
    assert "mob" in OPTIONAL_ROLES
    assert "perf" in OPTIONAL_ROLES


def test_role_catalog_descriptions():
    desc_be = RoleCatalog.get_role_description("05_xyn_kanade-backend")
    assert "backend" in desc_be.lower()

    desc_short = RoleCatalog.get_role_description("xyn")
    assert "Ritsuka" in desc_short or "Controller" in desc_short

    desc_unknown = RoleCatalog.get_role_description("non-existent")
    assert desc_unknown == "Unknown role"


def test_role_catalog_all_profiles():
    profiles = RoleCatalog.all_profiles()
    assert len(profiles) == 21
    assert "01_xyn_ritsuka-orchestrator" in profiles
    assert "13_xyn_rinne-tester" in profiles
    assert "21_xyn_suzune-performance" in profiles
