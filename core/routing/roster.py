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


def get_reviewer_for(specialist: str) -> str:
    """Return the independent reviewer profile for a specialist.
    
    Rinne (xyn-13-test) reviews all specialists. If Rinne is the specialist,
    Reika (xyn-14-aud) reviews Rinne.
    """
    if specialist == QA_PRIMARY:
        return QA_AUDITOR
    return QA_PRIMARY


def is_valid_profile(profile: str) -> bool:
    """Check if profile is allowlisted in roster."""
    return profile in ROSTER or profile == CONTROLLER
