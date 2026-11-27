"""Social Intent Resolution Engine.

Determines persona intentions, resolves invitation responses (accept/decline/postpone),
and enforces natural quiet periods without forced dialogue.
"""
from __future__ import annotations

import uuid
from typing import Dict, List, Optional

from .models import IntentStatus, RelationshipGraph, SocialAction, SocialIntent


class IntentEngine:
    """Evaluates world conditions and generates social intents for personas."""

    def __init__(self, relationship_graph: Optional[RelationshipGraph] = None):
        self.relationships = relationship_graph or RelationshipGraph()

    def handle_invitation(
        self,
        *,
        invitee_id: str,
        inviter_id: str,
        room_id: str,
        activity: str,
        current_activity: str,
        is_quiet_hours: bool,
        world_version: int,
    ) -> SocialIntent:
        """Resolve character response to a social invitation (SOC-01)."""
        intent_id = "INT-" + uuid.uuid4().hex[:10]

        # 1. Quiet hours or resting -> decline or postpone
        if is_quiet_hours or current_activity.lower() in ("sleep", "resting", "deep focus"):
            action = SocialAction.DECLINE if is_quiet_hours else SocialAction.POSTPONE
            reason = "Quiet hours in effect; declining late activity." if is_quiet_hours else "Currently focused on another activity; postponing."
            return SocialIntent(
                intent_id=intent_id,
                actor_id=invitee_id,
                action=action,
                target_id=inviter_id,
                room_id=room_id,
                world_version_seen=world_version,
                status=IntentStatus.VALIDATED,
                reason_summary=reason,
            )

        # 2. Check relationship affinity (SOC-03)
        rel = self.relationships.get_relationship(invitee_id, inviter_id)
        if rel.affinity < -0.3:
            return SocialIntent(
                intent_id=intent_id,
                actor_id=invitee_id,
                action=SocialAction.DECLINE,
                target_id=inviter_id,
                room_id=room_id,
                world_version_seen=world_version,
                status=IntentStatus.VALIDATED,
                reason_summary=f"Low affinity ({rel.affinity:.2f}); declining invitation.",
            )

        # 3. High affinity or neutral -> accept
        return SocialIntent(
            intent_id=intent_id,
            actor_id=invitee_id,
            action=SocialAction.JOIN_GROUP if activity.startswith("Group") else SocialAction.MOVE,
            target_id=inviter_id,
            room_id=room_id,
            world_version_seen=world_version,
            status=IntentStatus.VALIDATED,
            reason_summary=f"Affinity favorable ({rel.affinity:.2f}); accepting invitation.",
        )

    def evaluate_tick_intent(
        self,
        *,
        actor_id: str,
        current_room: str,
        is_quiet_hours: bool,
        world_version: int,
    ) -> SocialIntent:
        """Determine natural periodic behavior for a persona (SOC-02)."""
        intent_id = "INT-" + uuid.uuid4().hex[:10]

        # During quiet hours, agents naturally rest (SOC-02: zero artificial drama)
        if is_quiet_hours:
            return SocialIntent(
                intent_id=intent_id,
                actor_id=actor_id,
                action=SocialAction.REST,
                room_id=current_room,
                world_version_seen=world_version,
                status=IntentStatus.VALIDATED,
                reason_summary="Quiet period active; resting peacefully without forced interactions.",
            )

        return SocialIntent(
            intent_id=intent_id,
            actor_id=actor_id,
            action=SocialAction.OBSERVE,
            room_id=current_room,
            world_version_seen=world_version,
            status=IntentStatus.VALIDATED,
            reason_summary="Observing room environment and current occupants.",
        )
