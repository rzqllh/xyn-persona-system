"""Hermes direct-profile subprocess transport shared by the CLI and gateway."""
from __future__ import annotations

import os
import pathlib


class HermesTransportError(ValueError):
    """The requested Hermes invocation would conflict with the bridge policy."""


def chat_invocation(executable: str, profile: str | None, toolsets: str) -> tuple[list[str], dict[str, str]]:
    """Build a quiet chat invocation that takes the query from stdin."""
    if os.name == "nt" and pathlib.Path(executable).suffix.lower() in {".cmd", ".bat", ".ps1"}:
        raise HermesTransportError("Hermes must resolve to a native .exe")
    env = os.environ.copy()
    for setting in ("HERMES_YOLO_MODE", "HERMES_ACCEPT_HOOKS", "HERMES_IGNORE_RULES"):
        if env.get(setting, "").strip().lower() in {"1", "true", "yes", "on"}:
            raise HermesTransportError(f"Inherited {setting} conflicts with guarded profile execution")
    env["PYTHONIOENCODING"] = "utf-8"

    command = [executable]
    if profile:
        command.extend(["-p", profile])
    command.extend(["chat", "--cli", "-Q"])
    if toolsets:
        command.extend(["-t", toolsets])
    command.extend(["--query-file", "-"])
    return command, env
