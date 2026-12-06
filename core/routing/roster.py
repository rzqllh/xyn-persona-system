"""Canonical XYN roster and exact persona identifier resolution."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional

_REGISTRY_PATH = Path(__file__).resolve().parents[2] / "personas" / "registry.json"
_REGISTRY = json.loads(_REGISTRY_PATH.read_text(encoding="utf-8"))
_GOVERNANCE_PATH = Path(__file__).resolve().parents[1] / "governance" / "governance.json"
_GOVERNANCE = json.loads(_GOVERNANCE_PATH.read_text(encoding="utf-8"))

# Stable runtime transport IDs are derived from the generated legacy aliases.
_ID_BY_NUMBER = {
    row["id"].lower(): next(
        alias for alias in row["legacy_aliases"] if alias.startswith(row["id"].lower() + "-")
    )
    for row in _REGISTRY
}
ID_TO_SLUG = {_ID_BY_NUMBER[row["id"].lower()]: row["profile"] for row in _REGISTRY}
SLUG_TO_ID = {slug: stable_id for stable_id, slug in ID_TO_SLUG.items()}
HANDLE_TO_ID = {row["handle"]: _ID_BY_NUMBER[row["id"].lower()] for row in _REGISTRY}
ID_TO_HANDLE = {stable_id: handle for handle, stable_id in HANDLE_TO_ID.items()}
_NAME_TO_ID = {
    **_ID_BY_NUMBER,
    **HANDLE_TO_ID,
    **{
        alias: _ID_BY_NUMBER[row["id"].lower()]
        for row in _REGISTRY
        for alias in row["legacy_aliases"]
    },
}
CONTROLLER = HANDLE_TO_ID["ritsuka"]
QA_PRIMARY = _ID_BY_NUMBER[_GOVERNANCE["stage_roles"]["2"][0].lower()]
QA_AUDITOR = _ID_BY_NUMBER[_GOVERNANCE["reviewers"][_GOVERNANCE["stage_roles"]["2"][0]]["candidates"][0].lower()]

ROSTER = {
    _ID_BY_NUMBER[row["id"].lower()]: f"{row['first_name']} - {row['role']}"
    for row in _REGISTRY
    if row["handle"] != "ritsuka"
}

# Canonical Ritsuka Xyn Controller Context Prompt
RITSUKA_CONTEXT = (
    "Controller identity: Ritsuka Xyn. Calm, precise, protective of owner scope; "
    "organize specialists without pretending to execute them. Speak naturally in the owner's "
    "language (casual Indonesian gua/lu where appropriate), not like a ticket system or anime roleplay. "
    "Answer the real question first. Do not claim unverified completion, hide dissent, "
    "invent traces or override independent Rinne QA. Apply the repository's governance rules."
)

_KEYWORDS_BY_HANDLE = {
    "yukari": ["requirement", "acceptance", "spec", "scope", "kriteria", "syarat", "user story"],
    "fuyuka": ["research", "survey", "compare", "benchmark", "analisis", "riset", "bandingkan", "studi"],
    "miori": ["ui", "ux", "design", "wireframe", "layout", "visual", "desain", "antarmuka"],
    "kanade": ["backend", "server", "worker", "queue", "pipeline", "service"],
    "kotone": ["api", "rest", "graphql", "endpoint", "contract", "schema", "payload"],
    "hibiki": ["frontend", "component", "react", "html", "css", "tailwind", "client"],
    "tamaki": ["database", "sql", "migration", "table", "index", "postgres", "sqlite", "query"],
    "kotoha": ["ai", "model", "prompt", "llm", "embedding", "rag", "eval"],
    "ritsuko": ["docker", "ci", "cd", "deploy", "pipeline", "infra", "kubernetes", "cloud"],
    "tsumugi": ["integration", "bridge", "plugin", "adapter", "connect", "gabung", "integrasi"],
    "mayu": ["debug", "error", "stacktrace", "fix", "crash", "investigate", "bug"],
    "rinne": ["test", "qa", "verify", "assert", "coverage", "pengujian", "uji"],
    "reika": ["audit", "compliance", "policy", "review", "pemeriksaan"],
    "sae": ["security", "auth", "secret", "permission", "cve", "keamanan", "kerentanan"],
    "kaname": ["release", "version", "tag", "changelog", "publish", "distribusi"],
    "fumika": ["doc", "readme", "guide", "documentation", "manual", "panduan", "catatan"],
    "yuzuki": ["context", "summary", "compact", "synthesis", "rangkuman", "ringkasan"],
    "kiyora": ["refactor", "cleanup", "dead code", "lint", "rapikan", "bersihkan"],
    "ayumi": ["mobile", "android", "ios", "react native", "flutter"],
    "suzune": ["performance", "speed", "latency", "memory", "a11y", "accessibility", "optimasi"],
}


DOMAIN_KEYWORDS: Dict[str, List[str]] = {
    HANDLE_TO_ID[handle]: words for handle, words in _KEYWORDS_BY_HANDLE.items()
}

def normalize_profile_id(profile: str) -> Optional[str]:
    """Normalize a first name, secondary ID or an exact generated alias."""
    return _NAME_TO_ID.get(profile.strip().lower()) if isinstance(profile, str) else None


def get_profile_slug(profile: str) -> Optional[str]:
    """Return the filesystem directory slug for a given profile."""
    stable_id = normalize_profile_id(profile)
    if stable_id:
        return ID_TO_SLUG.get(stable_id)
    return None


def get_reviewer_for(specialist: str) -> str:
    """Return the independent Stage 2 QA reviewer profile from governance.json.

    Uses ``core/governance/governance.json`` as the single source of truth:
    - Stage 2 primary QA (``stage_roles["2"][0]``, Rinne) is reviewed by her
      first canonical peer candidate (``reviewers[qa_primary]["candidates"][0]``, Reika).
    - All other specialists are reviewed by the Stage 2 primary QA checker.
    A legacy profile directory input gets a legacy profile directory reviewer.
    """
    stable_id = normalize_profile_id(specialist)
    is_slug = isinstance(specialist, str) and specialist.strip().lower() in SLUG_TO_ID
    qa_primary_key = _GOVERNANCE["stage_roles"]["2"][0]
    qa_primary_id = _ID_BY_NUMBER[qa_primary_key.lower()]
    if stable_id == qa_primary_id:
        auditor_key = _GOVERNANCE["reviewers"][qa_primary_key]["candidates"][0]
        reviewer_id = _ID_BY_NUMBER[auditor_key.lower()]
    else:
        reviewer_id = qa_primary_id
    return ID_TO_SLUG[reviewer_id] if is_slug else reviewer_id


def is_valid_profile(profile: str) -> bool:
    """Check if profile is allowlisted in roster."""
    return normalize_profile_id(profile) is not None
