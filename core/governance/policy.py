"""XYN Governance and Safety Policy.

Defines execution mode taxonomy, truthful execution labels, side-effect safety rules,
and transport/owner authorization policies.
"""
from __future__ import annotations

import enum
import json
import pathlib
from typing import Any, Dict, FrozenSet, List, Optional, Set


class ExecutionMode(str, enum.Enum):
    """Truthful execution capability classifications."""
    NATIVE = "NATIVE"                  # Verified native agent-to-agent delegation
    DIRECT_PROFILE = "DIRECT_PROFILE"  # External dedicated profile subprocess (proven on Windows)
    ASSISTED = "ASSISTED"              # Main controller prompt-guided single session
    UNAVAILABLE = "UNAVAILABLE"        # Missing profile, broken runtime, or blocked dispatch


# Recognized runtime platforms
ALLOWED_PLATFORMS: FrozenSet[str] = frozenset({"local", "cli", "tui", "desktop"})

# High-risk side-effects that require explicit owner approval and must never be retried blindly
SIDE_EFFECT_KINDS: FrozenSet[str] = frozenset({
    "push",
    "merge",
    "publish",
    "deploy",
    "migration",
    "payment",
    "delete",
    "force-push",
    "restart-gateway",
    "rotate-secret",
})


class PolicyViolation(Exception):
    """Raised when an operation violates security, authorization, or execution policies."""
    pass


def validate_owner_allowlist(path: pathlib.Path) -> List[str]:
    """Validate and read the owner allowlist configuration.
    
    Requirements:
    - Must be a regular file (no symlinks) <= 4096 bytes.
    - Schema: {"telegram_user_ids": ["12345678", ...]}
    - IDs must be decimal numeric strings <= 20 chars, no duplicates, 1-10 IDs.
    """
    if path.is_symlink() or not path.is_file():
        raise PolicyViolation("Owner allowlist missing or invalid symlink; access denied")
    if path.stat().st_size > 4096:
        raise PolicyViolation("Owner allowlist file exceeds size limit (4KB)")

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise PolicyViolation("Owner allowlist is unreadable or malformed JSON") from exc

    if not isinstance(data, dict) or set(data) != {"telegram_user_ids"}:
        raise PolicyViolation("Owner allowlist schema invalid: expected only 'telegram_user_ids'")

    ids = data["telegram_user_ids"]
    if not isinstance(ids, list) or not (1 <= len(ids) <= 10):
        raise PolicyViolation("Owner allowlist must contain 1 to 10 Telegram user IDs")

    for uid in ids:
        if not isinstance(uid, str) or not uid.isdecimal() or len(uid) > 20:
            raise PolicyViolation(f"Invalid Telegram user ID in allowlist: {uid}")

    if len(ids) != len(set(ids)):
        raise PolicyViolation("Duplicate Telegram user IDs detected in allowlist")

    return ids


def is_authorized_session(
    platform: Optional[str],
    user_id: Optional[str],
    chat_type: Optional[str],
    allowed_user_ids: List[str],
) -> bool:
    """Evaluate whether a request meets owner-only authorization criteria.
    
    Rules:
    - Platform must be local/cli/tui/desktop, OR Telegram private DM with allowlisted owner.
    - Group chats and channel messages are strictly rejected.
    - Missing or unverified identity fails closed.
    """
    p = (platform or "").lower()

    # Local console / CLI / TUI / Desktop runs are authorized
    if p in ALLOWED_PLATFORMS:
        return True

    # Remote messaging platforms (e.g. Telegram)
    if p == "telegram":
        # Group chats strictly denied
        if (chat_type or "").lower() in ("group", "supergroup", "channel"):
            return False
        # User ID must be in allowed owner list
        if user_id and str(user_id) in allowed_user_ids:
            return True
        return False

    # Unknown or unverified platform fails closed
    return False
