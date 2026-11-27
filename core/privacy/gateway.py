"""Privacy-B Gateway Controller.

Acts as the single mandatory gate for all outbound social communications.
Verifies explicit consent, enforces payload classification, redacts logs,
and blocks any unauthorized tool or operational leak.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from .classifier import ContentCategory, PrivacyClassifier
from .transport import (
    MockGeminiTransport,
    QuotaExhaustedError,
    SocialTransport,
    SocialTransportError,
)

logger = logging.getLogger("xyn.privacy")


class PrivacyGateway:
    """Server-side boundary filter for external social model processing."""

    def __init__(
        self,
        transport: Optional[SocialTransport] = None,
        *,
        owner_consent_active: bool = False,
    ):
        self.transport = transport or MockGeminiTransport()
        self.owner_consent_active = owner_consent_active
        self.audit_log: List[Dict[str, Any]] = []

    def set_owner_consent(self, consent: bool) -> None:
        """Explicitly set or revoke owner consent for Gemini Free social transport."""
        self.owner_consent_active = consent

    def evaluate_outbound(
        self,
        *,
        speaker: str,
        listener: str,
        room: str,
        message: str,
        context_snippet: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Evaluate whether a proposed social message is safe to send externally."""
        # Check consent
        if not self.owner_consent_active:
            decision = {
                "allowed": False,
                "category": "CONSENT_REVOKED",
                "reason": "Owner has not granted or has revoked consent for external Gemini Free social processing.",
            }
            self._record_decision(speaker, listener, decision)
            return decision

        # Classify message text
        msg_category, msg_reason = PrivacyClassifier.classify(message)
        if msg_category != ContentCategory.SAFE_SOCIAL:
            decision = {
                "allowed": False,
                "category": msg_category.value,
                "reason": f"Message text failed privacy filter: {msg_reason}",
            }
            self._record_decision(speaker, listener, decision)
            return decision

        # Classify context snippet if present
        if context_snippet:
            ctx_category, ctx_reason = PrivacyClassifier.classify(context_snippet)
            if ctx_category != ContentCategory.SAFE_SOCIAL:
                decision = {
                    "allowed": False,
                    "category": ctx_category.value,
                    "reason": f"Context snippet failed privacy filter: {ctx_reason}",
                }
                self._record_decision(speaker, listener, decision)
                return decision

        # Safe social message approved
        decision = {
            "allowed": True,
            "category": ContentCategory.SAFE_SOCIAL.value,
            "reason": "Structured validation passed. Safe fictional social message.",
        }
        self._record_decision(speaker, listener, decision)
        return decision

    def send_social_message(
        self,
        *,
        speaker: str,
        listener: str,
        room: str,
        message: str,
        context_snippet: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Filter and send message to social plane transport."""
        eval_res = self.evaluate_outbound(
            speaker=speaker,
            listener=listener,
            room=room,
            message=message,
            context_snippet=context_snippet,
        )

        if not eval_res["allowed"]:
            return {
                "status": "BLOCKED",
                "category": eval_res["category"],
                "reason": eval_res["reason"],
                "outbound_called": False,
                "response": None,
            }

        # Dispatch via tool-less social transport
        try:
            res = self.transport.generate_social_response(
                speaker=speaker,
                listener=listener,
                room=room,
                message=message,
                context_snippet=context_snippet,
            )
        except QuotaExhaustedError as exc:
            # Rate limit or quota exhausted: defer conversation, preserve state, no paid fallback (SEC-05)
            decision = {
                "allowed": False,
                "category": "QUOTA_EXHAUSTED",
                "reason": str(exc),
            }
            self._record_decision(speaker, listener, decision)
            return {
                "status": "DEFERRED",
                "category": "QUOTA_EXHAUSTED",
                "reason": str(exc),
                "outbound_called": True,
                "response": None,
            }
        except SocialTransportError as exc:
            # Fail closed on unexpected transport/network failure
            decision = {
                "allowed": False,
                "category": "TRANSPORT_ERROR",
                "reason": str(exc),
            }
            self._record_decision(speaker, listener, decision)
            return {
                "status": "ERROR",
                "category": "TRANSPORT_ERROR",
                "reason": str(exc),
                "outbound_called": True,
                "response": None,
            }

        # Inbound response validation (SEC-02 / SEC-04)
        response_text = res.get("text", "")
        resp_category, _ = PrivacyClassifier.classify(response_text)
        if resp_category != ContentCategory.SAFE_SOCIAL:
            decision = {
                "allowed": False,
                "category": "INBOUND_VALIDATION_FAILED",
                "reason": f"Model response contained unsafe content ({resp_category.value})",
            }
            self._record_decision(speaker, listener, decision)
            return {
                "status": "BLOCKED",
                "category": "INBOUND_VALIDATION_FAILED",
                "reason": f"Model response contained unsafe content ({resp_category.value})",
                "outbound_called": True,
                "response": None,
            }

        return {
            "status": "SUCCESS",
            "category": "SAFE_SOCIAL",
            "outbound_called": True,
            "response": res,
        }

    def _record_decision(self, speaker: str, listener: str, decision: Dict[str, Any]) -> None:
        """Record decision for audit without saving raw secrets or sensitive text."""
        self.audit_log.append({
            "speaker": speaker,
            "listener": listener,
            "allowed": decision["allowed"],
            "category": decision["category"],
            "reason": decision["reason"],
        })
