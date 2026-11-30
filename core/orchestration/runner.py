"""Subprocess Execution Runner and Failure Classification.

Executes direct-profile Hermes subprocesses, enforces execution timeouts,
captures exit codes and outputs, and provides in-memory mock execution for testing.
"""
from __future__ import annotations

import abc
import re
import shutil
import subprocess
import tempfile
import time
from typing import Callable, Dict, List, Optional, Tuple

from ..hermes_transport import HermesTransportError, chat_invocation
from ..routing.roster import CONTROLLER, get_profile_slug, normalize_profile_id


def classify_failure(code: int, stdout: str, stderr: str) -> str:
    """Classify process execution failures into structured categories."""
    combined = (stdout + "\n" + stderr).lower()
    if code == 124 or "timed out" in combined:
        return "TIMEOUT"
    if "profile" in combined and ("not found" in combined or "unknown profile" in combined):
        return "PROFILE_NOT_FOUND"
    if "command not found" in combined or "not recognized" in combined or "executable file not found" in combined:
        return "MISSING_BINARY"
    if "traceback" in combined or "segmentation fault" in combined or "panic" in combined:
        return "HERMES_CRASH"
    if code != 0:
        return f"EXIT_NONZERO_{code}"
    return "SUCCESS"


class Runner(abc.ABC):
    """Abstract interface for agent profile execution."""

    @abc.abstractmethod
    def run(
        self,
        profile: Optional[str],
        prompt: str,
        timeout: int = 120,
        tools: str = "search",
    ) -> Tuple[int, str, str]:
        """Execute a prompt.
        
        Args:
            profile: Runtime transport profile ID or None for default controller.
            prompt: Task instruction or input text.
            timeout: Maximum execution seconds.
            tools: Permitted tools (default 'search' for read-only web search).
        Returns:
            (exit_code, stdout, stderr)
        """
        pass


class SubprocessRunner(Runner):
    """Executes real Hermes subprocesses using direct profiles."""

    def __init__(self, hermes_bin: Optional[str] = None):
        self.hermes_bin = hermes_bin or shutil.which("hermes") or "hermes"

    def run(
        self,
        profile: Optional[str],
        prompt: str,
        timeout: int = 120,
        tools: str = "search",
    ) -> Tuple[int, str, str]:
        try:
            cli_profile = get_profile_slug(profile) or profile if profile else None
            if normalize_profile_id(profile) == CONTROLLER:
                cli_profile = None
            cmd, env = chat_invocation(self.hermes_bin, cli_profile, tools)
            res = subprocess.run(
                cmd,
                input=prompt,
                env=env,
                capture_output=True,
                text=True,
                timeout=timeout,
                encoding="utf-8",
                errors="replace",
            )
            return res.returncode, res.stdout, res.stderr
        except HermesTransportError as exc:
            return 1, "", str(exc)
        except subprocess.TimeoutExpired as exc:
            out = (exc.stdout or b"").decode("utf-8", errors="replace")
            err = (exc.stderr or b"").decode("utf-8", errors="replace")
            err += f"\nProcess timed out after {timeout}s"
            return 124, out, err
        except FileNotFoundError:
            return 127, "", f"Binary '{self.hermes_bin}' not found in PATH"
        except Exception as exc:
            return 1, "", f"Unexpected execution error: {exc}"


class MockRunner(Runner):
    """Deterministic in-memory runner for unit and integration testing."""

    def __init__(self, handler: Optional[Callable[[Optional[str], str], Tuple[int, str, str]]] = None):
        self.handler = handler
        self.calls: List[Dict[str, Any]] = []
        self.canned_responses: Dict[str, Tuple[int, str, str]] = {}

    def set_response(self, profile: Optional[str], code: int, stdout: str, stderr: str = "") -> None:
        key = profile or "__controller__"
        self.canned_responses[key] = (code, stdout, stderr)

    def run(
        self,
        profile: Optional[str],
        prompt: str,
        timeout: int = 120,
        tools: str = "search",
    ) -> Tuple[int, str, str]:
        self.calls.append({"profile": profile, "prompt": prompt, "timeout": timeout, "tools": tools})
        if self.handler:
            return self.handler(profile, prompt)
        key = profile or "__controller__"
        if key in self.canned_responses:
            return self.canned_responses[key]
        return 0, f"Mock output for profile={profile}", ""
