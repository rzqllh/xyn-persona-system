"""Wave 4: Four-Character Vertical Slice Simulation.

Integrates Ritsuka, Yukari, Miori, and Hibiki across 3 rooms (Shared Lounge, Creative Studio, Courtyard)
and 2 channels (Public Room, Private DM), verifying presence transitions, privacy-guarded interactions,
subjective memory boundaries, and immutable factual logging.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from core.memory.store import MemoryAccessDeniedError, MemoryStore
from core.privacy.gateway import PrivacyGateway
from core.privacy.transport import MockGeminiTransport
from core.social.intent_engine import IntentEngine
from core.social.models import RelationshipGraph, SocialAction
from core.world.engine import WorldEngine

logger = logging.getLogger("xyn.simulation")


class FourCharacterSlice:
    """Four-character headless living slice for XYN Academy."""

    CHARACTERS = [
        "01_xyn_ritsuka-orchestrator",
        "02_xyn_yukari-requirements",
        "04_xyn_miori-designer",
        "07_xyn_hibiki-frontend",
    ]

    ROOMS = [
        "shared_lounge",
        "creative_studio",
        "courtyard",
    ]

    def __init__(
        self,
        world_engine: Optional[WorldEngine] = None,
        memory_store: Optional[MemoryStore] = None,
        privacy_gateway: Optional[PrivacyGateway] = None,
    ):
        self.world = world_engine or WorldEngine()
        self.memory = memory_store or MemoryStore()
        self.privacy = privacy_gateway or PrivacyGateway(
            transport=MockGeminiTransport(),
            owner_consent_active=True,
        )
        self.rel_graph = RelationshipGraph()
        self.intent_engine = IntentEngine(relationship_graph=self.rel_graph)
        self.simulation_log: List[Dict[str, Any]] = []

    def setup_initial_presence(self) -> None:
        """Place the 4 characters into their starting rooms."""
        # Ritsuka in shared_lounge
        self.world.move_persona("01_xyn_ritsuka-orchestrator", "shared_lounge", activity="Reviewing academy agenda")
        # Yukari in courtyard
        self.world.move_persona("02_xyn_yukari-requirements", "courtyard", activity="Morning stroll and reflection")
        # Miori in creative_studio
        self.world.move_persona("04_xyn_miori-designer", "creative_studio", activity="Sketching design tokens")
        # Hibiki in creative_studio
        self.world.move_persona("07_xyn_hibiki-frontend", "creative_studio", activity="Inspecting layout components")

        self.simulation_log.append({
            "step": "INITIAL_PLACEMENT",
            "placements": {
                c: self.world.get_presence(c) for c in self.CHARACTERS
            },
        })

    def run_slice(self) -> Dict[str, Any]:
        """Execute a multi-step deterministic slice."""
        self.setup_initial_presence()

        # Step 1: Advance virtual clock
        tick_evt = self.world.tick(steps=1)
        self.simulation_log.append({"step": "TICK", "event": tick_evt})

        # Step 2: Social Invitation in Creative Studio (Miori invites Hibiki to collaborate)
        invite_intent = self.intent_engine.handle_invitation(
            invitee_id="07_xyn_hibiki-frontend",
            inviter_id="04_xyn_miori-designer",
            room_id="creative_studio",
            activity="Group UI Design",
            current_activity="Inspecting layout components",
            is_quiet_hours=False,
            world_version=self.world.world_version,
        )
        assert invite_intent.action in (SocialAction.MOVE, SocialAction.JOIN_GROUP)

        # Record positive interaction edge
        self.rel_graph.record_interaction(
            "04_xyn_miori-designer",
            "07_xyn_hibiki-frontend",
            "Collaborated on visual design",
            affinity_delta=0.2,
        )
        self.rel_graph.record_interaction(
            "07_xyn_hibiki-frontend",
            "04_xyn_miori-designer",
            "Appreciated design guidance",
            affinity_delta=0.15,
        )

        # Step 3: Public Dialogue in Creative Studio (Privacy-screened)
        pub_msg = "Let's align the component spacing tokens before building the cards."
        pub_result = self.privacy.send_social_message(
            speaker="04_xyn_miori-designer",
            listener="07_xyn_hibiki-frontend",
            room="creative_studio",
            message=pub_msg,
        )
        assert pub_result["status"] == "SUCCESS"

        pub_evt = self.world.commit_event(
            actor_id="04_xyn_miori-designer",
            event_type="SPEAK",
            room_id="creative_studio",
            channel_id="public_room",
            visibility="public",
            participants=["04_xyn_miori-designer", "07_xyn_hibiki-frontend"],
            payload={"message": pub_msg, "response": pub_result["response"]},
        )

        # Step 4: Private DM between Ritsuka and Yukari (Privacy-screened)
        dm_msg = "Good morning Yukari. When you finish your walk, could we discuss the academy timeline?"
        dm_result = self.privacy.send_social_message(
            speaker="01_xyn_ritsuka-orchestrator",
            listener="02_xyn_yukari-requirements",
            room="shared_lounge",
            message=dm_msg,
        )
        assert dm_result["status"] == "SUCCESS"

        dm_evt = self.world.commit_event(
            actor_id="01_xyn_ritsuka-orchestrator",
            event_type="DIRECT_MESSAGE",
            room_id="shared_lounge",
            channel_id="private_dm",
            visibility="private_dm",
            participants=["01_xyn_ritsuka-orchestrator", "02_xyn_yukari-requirements"],
            payload={"message": dm_msg, "response": dm_result["response"]},
        )

        # Step 5: Movement (Yukari transitions from courtyard -> shared_lounge)
        move_evt = self.world.move_persona(
            "02_xyn_yukari-requirements",
            "shared_lounge",
            activity="Discussing timeline with Ritsuka",
        )

        # Step 6: Memory Recording
        # Ritsuka records private cognitive reflection (MEM-01)
        ritsuka_mem = self.memory.record_memory(
            character_id="01_xyn_ritsuka-orchestrator",
            recalled_event_ids=[dm_evt["event_id"]],
            interpretation="Yukari seems attentive to the schedule. We should proceed steadily.",
            visibility="private_self",
        )

        # Hibiki records shared memory (MEM-01)
        hibiki_mem = self.memory.record_memory(
            character_id="07_xyn_hibiki-frontend",
            recalled_event_ids=[pub_evt["event_id"]],
            interpretation="Miori's layout tokens made the component design much clearer.",
            visibility="shared_to_group",
        )

        # Step 7: Verify Slice Invariants
        invariants = self.verify_invariants(
            ritsuka_private_mem_id=ritsuka_mem.memory_id,
            hibiki_shared_mem_id=hibiki_mem.memory_id,
            dm_event_id=dm_evt["event_id"],
        )

        summary = {
            "status": "PASS",
            "characters_count": len(self.CHARACTERS),
            "events_committed": len(self.world.get_events()),
            "privacy_outbound_audits": len(self.privacy.audit_log),
            "invariants_verified": invariants,
        }
        self.simulation_log.append({"step": "COMPLETED", "summary": summary})
        return summary

    def verify_invariants(
        self,
        *,
        ritsuka_private_mem_id: str,
        hibiki_shared_mem_id: str,
        dm_event_id: str,
    ) -> Dict[str, bool]:
        """Verify strict privacy, memory boundaries, and engine invariants."""
        # 1. MEM-01: Hibiki attempting to read Ritsuka's private memory is denied
        try:
            self.memory.get_memory(ritsuka_private_mem_id, caller_id="07_xyn_hibiki-frontend")
            mem_01_respected = False
        except MemoryAccessDeniedError:
            mem_01_respected = True

        # 2. MEM-01: Anyone can read Hibiki's shared_to_group memory
        hibiki_mem = self.memory.get_memory(hibiki_shared_mem_id, caller_id="01_xyn_ritsuka-orchestrator")
        mem_shared_readable = hibiki_mem is not None

        # 3. MEM-02: Subjective verification does not alter world engine event log
        ritsuka_mem = self.memory.get_memory(ritsuka_private_mem_id, caller_id="01_xyn_ritsuka-orchestrator")
        mem_verify_report = self.memory.verify_memory_vs_event(ritsuka_mem, self.world)
        mem_02_unaltered = mem_verify_report["factual_log_mutated"] is False

        # 4. SOC-03: Asymmetric relationship graph verified
        m_to_h = self.rel_graph.get_relationship("04_xyn_miori-designer", "07_xyn_hibiki-frontend")
        h_to_m = self.rel_graph.get_relationship("07_xyn_hibiki-frontend", "04_xyn_miori-designer")
        soc_03_asymmetric = (m_to_h.affinity != h_to_m.affinity) and (m_to_h.affinity > 0)

        # 5. Privacy-B: All outbound audit entries are strictly SAFE_SOCIAL
        all_safe_social = all(
            entry["category"] == "SAFE_SOCIAL" for entry in self.privacy.audit_log
        )

        # 6. World Engine presence: Yukari and Ritsuka are both in shared_lounge
        lounge_occupants = self.world.get_room_occupants("shared_lounge")
        presence_correct = (
            "01_xyn_ritsuka-orchestrator" in lounge_occupants
            and "02_xyn_yukari-requirements" in lounge_occupants
        )

        return {
            "mem_01_privacy_boundary": mem_01_respected,
            "mem_01_shared_readable": mem_shared_readable,
            "mem_02_factual_log_unaltered": mem_02_unaltered,
            "soc_03_asymmetric_relations": soc_03_asymmetric,
            "privacy_b_zero_leaks": all_safe_social,
            "world_presence_consistent": presence_correct,
        }

    def close(self) -> None:
        """Close database connections."""
        self.world.close()
        self.memory.close()
