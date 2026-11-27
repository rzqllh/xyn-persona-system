"""Subjective Memory and Guided Evolution Data Structures."""
from __future__ import annotations

import dataclasses
from typing import Any, Dict, List, Optional


@dataclasses.dataclass
class SubjectiveMemory:
    """A character's personal cognitive interpretation of events (imperfect memory)."""
    memory_id: str
    character_id: str
    recalled_event_ids: List[str]
    interpretation: str
    confidence: float = 0.8
    visibility: str = "private_self"  # "private_self", "shared_to_character", "shared_to_group"
    recorded_at: str = ""
    correction_of: Optional[str] = None
    privacy_provenance: str = "fictional_private"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "memory_id": self.memory_id,
            "character_id": self.character_id,
            "recalled_event_ids": self.recalled_event_ids,
            "interpretation": self.interpretation,
            "confidence": self.confidence,
            "visibility": self.visibility,
            "recorded_at": self.recorded_at,
            "correction_of": self.correction_of,
            "privacy_provenance": self.privacy_provenance,
        }


@dataclasses.dataclass
class PersonalityEvolution:
    """Guided long-term trait development requiring multi-event empirical backing."""
    evolution_id: str
    character_id: str
    effective_at: str
    trait: str
    before_description: str
    after_description: str
    supporting_events: List[str]
    owner_influence: bool = False
    status: str = "proposed"  # "proposed", "accepted", "rejected"
    canon_immutables_checked: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "evolution_id": self.evolution_id,
            "character_id": self.character_id,
            "effective_at": self.effective_at,
            "trait": self.trait,
            "before_description": self.before_description,
            "after_description": self.after_description,
            "supporting_events": self.supporting_events,
            "owner_influence": self.owner_influence,
            "status": self.status,
            "canon_immutables_checked": self.canon_immutables_checked,
        }
