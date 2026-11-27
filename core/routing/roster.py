"""Canonical XYN 21-Persona Roster and Domain Definitions."""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

CONTROLLER = "xyn-01-xyn"
QA_PRIMARY = "xyn-13-test"
QA_AUDITOR = "xyn-14-aud"

# Canonical Ritsuka Xyn Controller Context Prompt
RITSUKA_CONTEXT = (
    "Controller identity: Ritsuka Xyn (Quinella). Calm, precise, protective of owner scope; "
    "organize specialists without pretending to execute them. Speak naturally in the owner's "
    "language (casual Indonesian gua/lu where appropriate), not like a ticket system or anime roleplay. "
    "Answer the real question first. Do not claim unverified completion, hide dissent, "
    "invent traces or override independent Rinne QA. Keep the Lion Guardian and existing "
    "main-SOUL governance intact."
)

ID_TO_SLUG: Dict[str, str] = {
    "xyn-01-xyn": "01_xyn_ritsuka-orchestrator",
    "xyn-02-req": "02_xyn_yukari-requirements",
    "xyn-03-res": "03_xyn_fuyuka-researcher",
    "xyn-04-des": "04_xyn_miori-designer",
    "xyn-05-be": "05_xyn_kanade-backend",
    "xyn-06-api": "06_xyn_kotone-api",
    "xyn-07-fe": "07_xyn_hibiki-frontend",
    "xyn-08-db": "08_xyn_tamaki-database",
    "xyn-09-ai": "09_xyn_kotoha-ai",
    "xyn-10-devops": "10_xyn_ritsuko-devops",
    "xyn-11-int": "11_xyn_tsumugi-integrator",
    "xyn-12-dbg": "12_xyn_mayu-debugger",
    "xyn-13-test": "13_xyn_rinne-tester",
    "xyn-14-aud": "14_xyn_reika-auditor",
    "xyn-15-sec": "15_xyn_sae-security",
    "xyn-16-rel": "16_xyn_kaname-release",
    "xyn-17-doc": "17_xyn_fumika-documenter",
    "xyn-18-ctx": "18_xyn_yuzuki-context",
    "xyn-19-clean": "19_xyn_kiyora-cleanup",
    "xyn-20-mob": "20_xyn_ayumi-mobile",
    "xyn-21-perf": "21_xyn_suzune-performance",
}

SLUG_TO_ID: Dict[str, str] = {v: k for k, v in ID_TO_SLUG.items()}

ROSTER: Dict[str, str] = {
    "xyn-02-req": "Yukari - requirements and acceptance criteria",
    "xyn-03-res": "Fuyuka - research and source evaluation",
    "xyn-04-des": "Miori - UI/UX and design architecture",
    "xyn-05-be": "Kanade - backend engineering",
    "xyn-06-api": "Kotone - API design",
    "xyn-07-fe": "Hibiki - frontend engineering",
    "xyn-08-db": "Tamaki - database design",
    "xyn-09-ai": "Kotoha - AI and ML",
    "xyn-10-devops": "Ritsuko - DevOps and operations",
    "xyn-11-int": "Tsumugi - integration",
    "xyn-12-dbg": "Mayu - debugging",
    "xyn-13-test": "Rinne - test and independent QA",
    "xyn-14-aud": "Reika - audit",
    "xyn-15-sec": "Sae - security review",
    "xyn-16-rel": "Kaname - release management",
    "xyn-17-doc": "Fumika - documentation",
    "xyn-18-ctx": "Yuzuki - context synthesis",
    "xyn-19-clean": "Kiyora - refactoring",
    "xyn-20-mob": "Ayumi - mobile engineering",
    "xyn-21-perf": "Suzune - performance and accessibility",
}

DOMAIN_KEYWORDS: Dict[str, List[str]] = {
    "xyn-02-req": ["requirement", "acceptance", "spec", "scope", "kriteria", "syarat", "user story"],
    "xyn-03-res": ["research", "survey", "compare", "benchmark", "analisis", "riset", "bandingkan", "studi"],
    "xyn-04-des": ["ui", "ux", "design", "wireframe", "layout", "visual", "desain", "antarmuka"],
    "xyn-05-be": ["backend", "server", "worker", "queue", "pipeline", "service"],
    "xyn-06-api": ["api", "rest", "graphql", "endpoint", "contract", "schema", "payload"],
    "xyn-07-fe": ["frontend", "component", "react", "html", "css", "tailwind", "client"],
    "xyn-08-db": ["database", "sql", "migration", "table", "index", "postgres", "sqlite", "query"],
    "xyn-09-ai": ["ai", "model", "prompt", "llm", "embedding", "rag", "eval"],
    "xyn-10-devops": ["docker", "ci", "cd", "deploy", "pipeline", "infra", "kubernetes", "cloud"],
    "xyn-11-int": ["integration", "bridge", "plugin", "adapter", "connect", "gabung", "integrasi"],
    "xyn-12-dbg": ["debug", "error", "stacktrace", "fix", "crash", "investigate", "bug"],
    "xyn-13-test": ["test", "qa", "verify", "assert", "coverage", "pengujian", "uji"],
    "xyn-14-aud": ["audit", "compliance", "policy", "review", "pemeriksaan"],
    "xyn-15-sec": ["security", "auth", "secret", "permission", "cve", "keamanan", "kerentanan"],
    "xyn-16-rel": ["release", "version", "tag", "changelog", "publish", "distribusi"],
    "xyn-17-doc": ["doc", "readme", "guide", "documentation", "manual", "panduan", "catatan"],
    "xyn-18-ctx": ["context", "summary", "compact", "synthesis", "rangkuman", "ringkasan"],
    "xyn-19-clean": ["refactor", "cleanup", "dead code", "lint", "rapikan", "bersihkan"],
    "xyn-20-mob": ["mobile", "android", "ios", "react native", "flutter"],
    "xyn-21-perf": ["performance", "speed", "latency", "memory", "a11y", "accessibility", "optimasi"],
}


def normalize_profile_id(profile: str) -> Optional[str]:
    """Normalize any profile representation (stable ID, numerical slug, or role suffix) to stable ID."""
    if not isinstance(profile, str):
        return None
    p = profile.strip().lower()
    if p in ID_TO_SLUG:
        return p
    if p in SLUG_TO_ID:
        return SLUG_TO_ID[p]
    if p in (CONTROLLER, "01-xyn", "xyn", "xyn-xyn", "controller", "ritsuka"):
        return CONTROLLER
    for stable_id in ID_TO_SLUG:
        if stable_id.endswith(f"-{p}") or stable_id == f"xyn-{p}":
            return stable_id
    for slug in SLUG_TO_ID:
        if p == slug or p in slug.split("_")[-1]:
            return SLUG_TO_ID[slug]
    return None


def get_profile_slug(profile: str) -> Optional[str]:
    """Return the filesystem directory slug for a given profile."""
    stable_id = normalize_profile_id(profile)
    if stable_id:
        return ID_TO_SLUG.get(stable_id)
    return None


def get_reviewer_for(specialist: str) -> str:
    """Return the independent reviewer profile for a specialist.
    
    Rinne (xyn-13-test / 13_xyn_rinne-tester) reviews all specialists. If Rinne is the specialist,
    Reika (xyn-14-aud / 14_xyn_reika-auditor) reviews Rinne.
    Preserves input format (numerical slug vs stable ID).
    """
    stable_id = normalize_profile_id(specialist)
    is_slug = specialist in SLUG_TO_ID or (specialist and specialist.startswith(("0", "1", "2")) and "_" in specialist)
    if stable_id == QA_PRIMARY:
        reviewer_id = QA_AUDITOR
    else:
        reviewer_id = QA_PRIMARY
    return ID_TO_SLUG[reviewer_id] if is_slug else reviewer_id


def is_valid_profile(profile: str) -> bool:
    """Check if profile is allowlisted in roster."""
    if not isinstance(profile, str):
        return False
    if profile in ROSTER or profile == CONTROLLER:
        return True
    return normalize_profile_id(profile) is not None
