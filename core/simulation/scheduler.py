"""Local Social Scheduler for Living Academy Runtime Autonomy.

Advances virtual world time, coordinates room movements, enforces quiet periods,
and rate-limits social interactions without calling external models on every tick.
Pauses simulation when host stops (zero fabricated offline dialogues).
"""
from __future__ import annotations

import logging
import threading
import time
from typing import Any, Dict, List, Optional

from core.privacy.gateway import PrivacyGateway
from core.social.intent_engine import IntentEngine
from core.social.models import RelationshipGraph, SocialAction
from core.world.clock import VirtualClock
from core.world.engine import WorldEngine

logger = logging.getLogger("xyn.scheduler")


class SocialScheduler:
    """Safe, headless social scheduler for Academy character autonomy."""

    def __init__(
        self,
        world_engine: WorldEngine,
        relationship_graph: Optional[RelationshipGraph] = None,
        privacy_gateway: Optional[PrivacyGateway] = None,
        *,
        tick_interval_sec: float = 1.0,
    ):
        self.world = world_engine
        self.rel_graph = relationship_graph or RelationshipGraph()
        self.intent_engine = IntentEngine(relationship_graph=self.rel_graph)
        self.privacy = privacy_gateway
        self.tick_interval_sec = tick_interval_sec

        self.is_running = False
        self._thread: Optional[threading.Thread] = None
        self._lock = threading.RLock()
        self.tick_history: List[Dict[str, Any]] = []

    def step_simulation(self) -> Dict[str, Any]:
        """Execute exactly one simulation step across active personas."""
        with self._lock:
            # 1. Advance virtual clock by 1 tick
            tick_event = self.world.tick(steps=1)
            time_of_day = tick_event["payload"]["time_of_day"]
            is_quiet = time_of_day == "Night"

            actions_taken = []

            # 2. Evaluate personas currently in the world
            # Gather unique personas from presence table
            cur = self.world.con.execute("SELECT persona_id, room_id, current_activity FROM persona_presence")
            rows = cur.fetchall()

            for row in rows:
                p_id = row["persona_id"]
                room = row["room_id"]

                intent = self.intent_engine.evaluate_tick_intent(
                    actor_id=p_id,
                    current_room=room,
                    is_quiet_hours=is_quiet,
                    world_version=self.world.world_version,
                )

                if intent.action == SocialAction.REST:
                    # Persona rests quietly; no dialogue or movement
                    actions_taken.append({"persona_id": p_id, "action": "REST", "room": room})
                else:
                    actions_taken.append({"persona_id": p_id, "action": "OBSERVE", "room": room})

            summary = {
                "world_version": self.world.world_version,
                "current_tick": tick_event["payload"]["current_tick"],
                "time_of_day": time_of_day,
                "actions_count": len(actions_taken),
                "actions": actions_taken,
            }
            self.tick_history.append(summary)
            return summary

    def start(self) -> None:
        """Start the background autonomous tick loop."""
        with self._lock:
            if self.is_running:
                return
            self.is_running = True
            self._thread = threading.Thread(target=self._run_loop, daemon=True)
            self._thread.start()

    def _run_loop(self) -> None:
        while self.is_running:
            try:
                self.step_simulation()
            except Exception as e:
                logger.error(f"Scheduler tick error: {e}")
            time.sleep(self.tick_interval_sec)

    def stop(self) -> None:
        """Pause simulation immediately when host stops (zero fabricated offline activity)."""
        with self._lock:
            self.is_running = False
            if self._thread and self._thread.is_alive():
                self._thread.join(timeout=2.0)
                self._thread = None
