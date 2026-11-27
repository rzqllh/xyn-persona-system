"""XYN Living Academy Room Graph and Topology.

Defines the spatial architecture of the academy: common areas, studios, lounges,
dormitories, and directional connection topology.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set


@dataclass(frozen=True)
class Room:
    room_id: str
    display_name: str
    description: str
    is_dorm: bool = False
    dorm_faction: Optional[str] = None
    capacity: int = 10
    adjacent_rooms: Set[str] = field(default_factory=set)


# Canonical 2.5D Academy Spatial Layout
ROOMS: Dict[str, Room] = {
    "courtyard": Room(
        room_id="courtyard",
        display_name="Central Courtyard",
        description="The open landscaped heart of the academy with stone pathways connecting all wings.",
        capacity=25,
        adjacent_rooms={"shared_lounge", "library_archives", "game_lounge", "dorm_astraea", "dorm_hermetica", "dorm_valkyrie"},
    ),
    "shared_lounge": Room(
        room_id="shared_lounge",
        display_name="Shared Lounge",
        description="The primary social hall with comfortable seating, tea counters, and open discussion areas.",
        capacity=15,
        adjacent_rooms={"courtyard", "creative_studio", "game_lounge"},
    ),
    "creative_studio": Room(
        room_id="creative_studio",
        display_name="Creative Studio",
        description="A vibrant workspace equipped for UI prototyping, drafting, visual art, and architecture.",
        capacity=10,
        adjacent_rooms={"shared_lounge", "library_archives"},
    ),
    "game_lounge": Room(
        room_id="game_lounge",
        display_name="Game Lounge",
        description="Recreation room featuring tactical board games, rhythm games, and casual relaxation.",
        capacity=10,
        adjacent_rooms={"shared_lounge", "courtyard"},
    ),
    "library_archives": Room(
        room_id="library_archives",
        display_name="Library Archives",
        description="A quiet, high-ceiling repository of research manuscripts, data ledgers, and reference lore.",
        capacity=12,
        adjacent_rooms={"courtyard", "creative_studio"},
    ),
    "dorm_astraea": Room(
        room_id="dorm_astraea",
        display_name="Astraea Dormitory",
        description="The Command & Governance wing with navy and silver motifs. Ritsuka resides here.",
        is_dorm=True,
        dorm_faction="Astraea",
        capacity=7,
        adjacent_rooms={"courtyard"},
    ),
    "dorm_hermetica": Room(
        room_id="dorm_hermetica",
        display_name="Hermetica Dormitory",
        description="The Forensics & Theory wing with charcoal and gold tones.",
        is_dorm=True,
        dorm_faction="Hermetica",
        capacity=7,
        adjacent_rooms={"courtyard"},
    ),
    "dorm_valkyrie": Room(
        room_id="dorm_valkyrie",
        display_name="Valkyrie Dormitory",
        description="The Vanguard & High-Velocity Ops wing in clean cobalt and white.",
        is_dorm=True,
        dorm_faction="Valkyrie",
        capacity=7,
        adjacent_rooms={"courtyard"},
    ),
}


class RoomGraph:
    """Manages spatial navigation, adjacency validation, and pathfinding."""

    @staticmethod
    def get_room(room_id: str) -> Optional[Room]:
        return ROOMS.get(room_id)

    @staticmethod
    def is_valid_room(room_id: str) -> bool:
        return room_id in ROOMS

    @staticmethod
    def can_transition(from_room: str, to_room: str) -> bool:
        """Verify whether an agent can move directly between two rooms."""
        if from_room == to_room:
            return True
        r = ROOMS.get(from_room)
        return r is not None and to_room in r.adjacent_rooms

    @staticmethod
    def all_room_ids() -> List[str]:
        return list(ROOMS.keys())
