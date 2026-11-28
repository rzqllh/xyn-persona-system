"""Parse the portable XYN prompt commands and classify their work tiers."""
from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum

from .roster import CONTROLLER, HANDLE_TO_ID


class Tier(str, Enum):
    PATCH = "TIER_1_PATCH"
    FEATURE = "TIER_2_FEATURE"
    RELEASE = "TIER_3_RELEASE"


@dataclass(frozen=True)
class Invocation:
    kind: str
    task: str
    forced_profile: str | None = None
    tier_override: Tier | None = None


def parse_invocation(text: str) -> Invocation | None:
    """Return None for callers who pass a task rather than a XYN command."""
    match = re.fullmatch(r"xyn(?:\s+(.*))?", text.strip(), re.IGNORECASE | re.DOTALL)
    if match is None:
        return None
    body = match[1] or ""
    tier = None
    if re.match(r"--tier(?:\s|$)", body):
        fields = body.split(maxsplit=2)
        if len(fields) < 3:
            raise ValueError("Use xyn --tier TIER_2_FEATURE <task>.")
        try:
            tier = Tier(fields[1].upper())
        except ValueError:
            raise ValueError("Choose TIER_1_PATCH, TIER_2_FEATURE or TIER_3_RELEASE.") from None
        body = fields[2]

    if not body or body.startswith("--"):
        raise ValueError("Use xyn <task>, xyn @name <task>, xyn review or xyn status.")
    if body.lower() in ("review", "status"):
        if tier is not None:
            raise ValueError("--tier applies to a task.")
        return Invocation(body.lower(), "")

    forced_profile = None
    if body.startswith("@"):
        fields = body.split(maxsplit=1)
        forced_profile = HANDLE_TO_ID.get(fields[0][1:].lower())
        if not forced_profile or forced_profile == CONTROLLER or len(fields) != 2:
            raise ValueError("Use xyn @<specialist-first-name> <task>.")
        body = fields[1]

    return Invocation("task", body, forced_profile, tier)


_RELEASE = re.compile(
    r"\b(?:deploy(?:ment)?|rollout|breaking change\w*|core architecture|"
    r"production release|system release|arsitektur inti|rilis sistem|deploy produksi)\b",
    re.IGNORECASE,
)
_FEATURE = re.compile(
    r"\b(?:feature|fitur|cross[- ]domain|lintas[- ]domain|new (?:api|endpoint|component)|"
    r"(?:api|endpoint|komponen) baru|migrat\w*|migrasi|integrat\w*|integrasi)\b",
    re.IGNORECASE,
)
_PATCH = re.compile(
    r"\b(?:typo|bugfix|small (?:bug|fix)|minor (?:bug|fix|styling)|"
    r"local(?:ized)? (?:bug|fix)|styling|spelling|salah ketik|bug kecil|perbaikan lokal)\b",
    re.IGNORECASE,
)


def select_tier(invocation: Invocation, support_count: int = 0) -> Tier:
    """Apply governance §5.1, erring towards feature for unclassified changes."""
    if invocation.tier_override is not None:
        return invocation.tier_override
    if invocation.kind == "review":
        return Tier.PATCH
    if _RELEASE.search(invocation.task):
        return Tier.RELEASE
    if support_count or _FEATURE.search(invocation.task):
        return Tier.FEATURE
    if _PATCH.search(invocation.task):
        return Tier.PATCH
    return Tier.FEATURE
