"""Wave 7: Full 21-Persona Academy Expansion and Scale Benchmark.

Simulates all 21 personas across the 3 Dormitories and Common Areas:
- Astraea (7): Ritsuka (Sovereign/Canon), Yukari, Fuyuka, Miori, Kanade, Kotone, Hibiki.
- Hermetica (7): Tamaki, Kotoha, Ritsuko, Tsumugi, Mayu, Rinne, Reika.
- Valkyrie (7): Sae, Kaname, Fumika, Yuzuki, Kiyora, Ayumi, Suzune.

Verifies tick latency, presence graph concurrency, memory scaling, and event integrity.
"""
from __future__ import annotations

import time
import tracemalloc
from typing import Any, Dict, List, Optional

from core.governance.catalog import RoleCatalog
from core.memory.store import MemoryStore
from core.privacy.gateway import PrivacyGateway
from core.privacy.transport import MockGeminiTransport
from core.routing.roster import get_profile_slug
from core.social.intent_engine import IntentEngine
from core.social.models import RelationshipGraph
from core.world.engine import WorldEngine


class AcademyFullSimulation:
    """Full-scale headless simulation harness for all 21 Academy personas."""

    DORM_DISTRIBUTION = {
        "dorm_astraea": [
            "01_xyn_ritsuka-orchestrator",
            "02_xyn_yukari-requirements",
            "03_xyn_fuyuka-researcher",
            "04_xyn_miori-designer",
            "05_xyn_kanade-backend",
            "06_xyn_kotone-api",
            "07_xyn_hibiki-frontend",
        ],
        "dorm_hermetica": [
            "08_xyn_tamaki-database",
            "09_xyn_kotoha-ai",
            "10_xyn_ritsuko-devops",
            "11_xyn_tsumugi-integrator",
            "12_xyn_mayu-debugger",
            "13_xyn_rinne-tester",
            "14_xyn_reika-auditor",
        ],
        "dorm_valkyrie": [
            "15_xyn_sae-security",
            "16_xyn_kaname-release",
            "17_xyn_fumika-documenter",
            "18_xyn_yuzuki-context",
            "19_xyn_kiyora-cleanup",
            "20_xyn_ayumi-mobile",
            "21_xyn_suzune-performance",
        ],
    }

    COMMON_ROOMS = [
        "shared_lounge",
        "creative_studio",
        "game_lounge",
        "library_archives",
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

    def place_all_personas_in_dorms(self) -> None:
        """Initialize all 21 personas in their respective dorms (7 per dorm)."""
        for dorm_id, personas in self.DORM_DISTRIBUTION.items():
            for p in personas:
                self.world.move_persona(
                    p,
                    dorm_id,
                    activity="Morning preparation and reflection",
                )

    def run_benchmark_cycle(self, ticks: int = 10) -> Dict[str, Any]:
        """Run multi-tick benchmark measuring performance, presence, and memory."""
        tracemalloc.start()
        start_time = time.perf_counter()

        self.place_all_personas_in_dorms()

        # Verify initial distribution: exactly 7 in each of the 3 dorms
        for dorm_id, expected_members in self.DORM_DISTRIBUTION.items():
            occupants = self.world.get_room_occupants(dorm_id)
            assert len(occupants) == 7, f"Dorm {dorm_id} expected 7 occupants, got {len(occupants)}"

        tick_durations: List[float] = []

        # Simulate movement cycle to courtyard and common rooms
        for t in range(ticks):
            t_start = time.perf_counter()

            # 1. World Tick
            self.world.tick(steps=1)

            # 2. Move personas through connecting pathways
            # E.g., Ritsuka moves to shared_lounge, Tamaki to library_archives, etc.
            if t == 1:
                # Transition some personas from dorms to courtyard
                self.world.move_persona("01_xyn_ritsuka-orchestrator", "courtyard", activity="Morning walk")
                self.world.move_persona("08_xyn_tamaki-database", "courtyard", activity="Walking to archives")
                self.world.move_persona("15_xyn_sae-security", "courtyard", activity="Patrolling campus perimeter")
            elif t == 2:
                # Transition to destination rooms
                self.world.move_persona("01_xyn_ritsuka-orchestrator", "shared_lounge", activity="Reviewing academy agenda")
                self.world.move_persona("08_xyn_tamaki-database", "library_archives", activity="Archiving database schemas")
                self.world.move_persona("15_xyn_sae-security", "game_lounge", activity="Inspecting perimeter sensors")

            t_end = time.perf_counter()
            tick_durations.append(t_end - t_start)

        total_elapsed = time.perf_counter() - start_time
        current_mem, peak_mem = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        avg_tick_ms = (sum(tick_durations) / len(tick_durations)) * 1000
        peak_mem_mb = peak_mem / (1024 * 1024)

        return {
            "total_personas": 21,
            "ticks_executed": ticks,
            "total_events": len(self.world.get_events()),
            "total_elapsed_sec": round(total_elapsed, 4),
            "avg_tick_latency_ms": round(avg_tick_ms, 3),
            "peak_memory_mb": round(peak_mem_mb, 3),
            "latency_under_50ms": avg_tick_ms < 50.0,
            "memory_under_20mb": peak_mem_mb < 20.0,
        }

    def close(self) -> None:
        """Close resources cleanly."""
        self.world.close()
        self.memory.close()
