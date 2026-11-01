"""Unit tests for governance policy, owner allowlists, and execution modes."""
from __future__ import annotations

import tempfile
import pathlib
import pytest
from core.governance.policy import (
    ExecutionMode,
    PolicyViolation,
    is_authorized_session,
    validate_owner_allowlist,
)


def test_validate_owner_allowlist_valid():
    with tempfile.NamedTemporaryFile("w+", delete=False, suffix=".json") as f:
        f.write('{"telegram_user_ids": ["12345678", "87654321"]}')
        p = pathlib.Path(f.name)

    try:
        uids = validate_owner_allowlist(p)
        assert uids == ["12345678", "87654321"]
    finally:
        p.unlink(missing_ok=True)


def test_validate_owner_allowlist_rejects_duplicates_and_invalid():
    with tempfile.NamedTemporaryFile("w+", delete=False, suffix=".json") as f:
        f.write('{"telegram_user_ids": ["12345", "12345"]}')
        p = pathlib.Path(f.name)

    try:
        with pytest.raises(PolicyViolation, match="Duplicate"):
            validate_owner_allowlist(p)
    finally:
        p.unlink(missing_ok=True)


def test_is_authorized_session():
    owners = ["123456"]

    # Local / CLI / Desktop always authorized
    assert is_authorized_session("cli", None, None, owners) is True
    assert is_authorized_session("local", None, None, owners) is True

    # Telegram DM from authorized owner
    assert is_authorized_session("telegram", "123456", "private", owners) is True

    # Telegram group chat rejected even if owner is member
    assert is_authorized_session("telegram", "123456", "group", owners) is False
    assert is_authorized_session("telegram", "123456", "supergroup", owners) is False

    # Unauthorized telegram user rejected
    assert is_authorized_session("telegram", "999999", "private", owners) is False
