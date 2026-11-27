"""Tool-less Social Plane Transport and Mock Provider.

Enforces least-privilege tool-less execution: no system tools, no shell, no web access.
Strictly local or sandboxed mock transport for deterministic testing without external side effects.
"""
from __future__ import annotations

import abc
import time
from typing import Any, Dict, List, Optional, Tuple


class SocialTransportError(Exception):
    """Raised when transport fails or encounters quota/network issues."""
    pass


class QuotaExhaustedError(SocialTransportError):
    """Raised on 429 rate limit or exhausted quota."""
    pass


class SocialTransport(abc.ABC):
    """Abstract interface for character social inference."""

    @abc.abstractmethod
    def generate_social_response(
        self,
        *,
        speaker: str,
        listener: str,
        room: str,
        message: str,
        context_snippet: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Generate response in the social plane. No tools allowed."""
        pass


class MockGeminiTransport(SocialTransport):
    """Mock Gemini Free provider with quota tracking and simulated 429 response."""

    def __init__(
        self,
        *,
        max_rpm: int = 15,
        fail_with_429: bool = False,
        canned_responses: Optional[List[str]] = None,
    ):
        self.max_rpm = max_rpm
        self.fail_with_429 = fail_with_429
        self.canned_responses = canned_responses or []
        self.call_history: List[Dict[str, Any]] = []

    def generate_social_response(
        self,
        *,
        speaker: str,
        listener: str,
        room: str,
        message: str,
        context_snippet: Optional[str] = None,
    ) -> Dict[str, Any]:
        if self.fail_with_429:
            raise QuotaExhaustedError("Gemini Free rate limit exceeded (HTTP 429: ResourceExhausted)")

        # Record call for audit verification
        call_record = {
            "timestamp": time.time(),
            "speaker": speaker,
            "listener": listener,
            "room": room,
            "message": message,
            "context_snippet": context_snippet,
        }
        self.call_history.append(call_record)

        if self.canned_responses:
            reply_text = self.canned_responses.pop(0)
        else:
            reply_text = f"Halo {speaker}, gua lagi santai di {room}. Ada yang mau diobrolin?"

        return {
            "speaker": listener,
            "listener": speaker,
            "room": room,
            "text": reply_text,
            "provider": "gemini-free-mock",
            "tools_exposed": [],
            "latency_ms": 12,
        }


class LiveGeminiTransport(SocialTransport):
    """Real tool-less Gemini Free transport adapter connecting to Google Generative AI REST API."""

    ENDPOINT_TEMPLATE = (
        "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    )

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        model: str = "gemini-1.5-flash",
        timeout: float = 12.0,
        max_retries: int = 1,
    ):
        import os
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries

    def generate_social_response(
        self,
        *,
        speaker: str,
        listener: str,
        room: str,
        message: str,
        context_snippet: Optional[str] = None,
    ) -> Dict[str, Any]:
        import json
        import urllib.error
        import urllib.request

        if not self.api_key:
            raise SocialTransportError(
                "Gemini API key not found in environment (BLOCKED — CREDENTIAL NOT AVAILABLE). "
                "Set GEMINI_API_KEY or inject approved credential."
            )

        endpoint = self.ENDPOINT_TEMPLATE.format(model=self.model)

        prompt_text = (
            f"You are roleplaying as {listener} in the fictional academy room '{room}'. "
            f"{speaker} says to you: \"{message}\".\n"
            "Reply naturally in character (Indonesian / casual Japanese style as appropriate). "
            "Keep it brief (1-3 sentences). Do NOT include code, commands, or system technical facts."
        )
        if context_snippet:
            prompt_text = f"Context: {context_snippet}\n" + prompt_text

        # Strictly tool-less payload
        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": prompt_text}],
                }
            ],
            "systemInstruction": {
                "parts": [
                    {
                        "text": (
                            "You are a character in the XYN Living Academy. "
                            "This is a fictional social interaction. "
                            "You have NO tools, NO command execution abilities, and NO access to files."
                        )
                    }
                ]
            },
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 250,
            },
        }

        req_data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            endpoint,
            data=req_data,
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": self.api_key,
            },
            method="POST",
        )

        start_time = time.time()
        attempts = 0
        last_error = None

        while attempts <= self.max_retries:
            attempts += 1
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    resp_body = json.loads(resp.read().decode("utf-8"))
                    candidates = resp_body.get("candidates", [])
                    if not candidates:
                        raise SocialTransportError("Empty candidates returned from Gemini API")

                    parts = candidates[0].get("content", {}).get("parts", [])
                    reply_text = parts[0].get("text", "").strip() if parts else ""
                    elapsed_ms = int((time.time() - start_time) * 1000)

                    return {
                        "speaker": listener,
                        "listener": speaker,
                        "room": room,
                        "text": reply_text,
                        "provider": f"gemini-free-{self.model}",
                        "tools_exposed": [],
                        "latency_ms": elapsed_ms,
                    }
            except urllib.error.HTTPError as exc:
                if exc.code == 429:
                    raise QuotaExhaustedError("Gemini Free rate limit exceeded (HTTP 429: ResourceExhausted)")
                last_error = exc
                if exc.code >= 500 and attempts <= self.max_retries:
                    time.sleep(1.0)
                    continue
                raise SocialTransportError(f"Gemini API returned HTTP {exc.code}: {exc.reason}")
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                last_error = exc
                if attempts <= self.max_retries:
                    time.sleep(1.0)
                    continue
                raise SocialTransportError(f"Gemini API connection failed: {exc}")

        raise SocialTransportError(f"Gemini API call failed after retries: {last_error}")
