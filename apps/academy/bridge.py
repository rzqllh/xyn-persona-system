"""XYN Academy State Bridge.

Coordinates the headless World Engine, Memory Store, Privacy Gateway,
and Operational Ledger for web observability.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from core.evidence.ledger import Ledger
from core.evidence.report import get_default_runs_dir
from core.governance.catalog import RoleCatalog
from core.memory.store import MemoryStore
from core.privacy.gateway import PrivacyGateway
from core.privacy.transport import LiveGeminiTransport, MockGeminiTransport, SocialTransport
from core.routing.roster import ROSTER, get_profile_slug, normalize_profile_id
from core.social.intent_engine import IntentEngine
from core.social.models import RelationshipGraph
from core.world.engine import WorldEngine
from core.world.room_graph import ROOMS, RoomGraph


class AcademyBridge:
    """Bridge unifying simulation state and read-only operational telemetry."""

    def __init__(
        self,
        world_engine: Optional[WorldEngine] = None,
        memory_store: Optional[MemoryStore] = None,
        privacy_gateway: Optional[PrivacyGateway] = None,
        ledger: Optional[Ledger] = None,
        ledger_db_path: str = ":memory:",
        relationship_graph: Optional[RelationshipGraph] = None,
        rel_db_path: str = ":memory:",
        *,
        owner_consent_active: Optional[bool] = None,
        transport_mode: Optional[str] = None,
    ):
        self.world = world_engine or WorldEngine()
        self.memory = memory_store or MemoryStore()
        if privacy_gateway is not None:
            self.privacy = privacy_gateway
        else:
            if owner_consent_active is None:
                env_consent = os.environ.get("XYN_ACADEMY_OWNER_CONSENT", "").strip().lower()
                consent = env_consent in {"1", "true", "yes", "on"}
            else:
                consent = bool(owner_consent_active)
            mode = (
                transport_mode
                if transport_mode is not None
                else os.environ.get("XYN_ACADEMY_TRANSPORT", "mock")
            ).strip().lower()
            if mode == "mock":
                transport: SocialTransport = MockGeminiTransport()
            elif mode == "live":
                transport = LiveGeminiTransport()
            else:
                raise ValueError(f"Unsupported academy transport mode: {mode!r}")
            self.privacy = PrivacyGateway(
                transport=transport,
                owner_consent_active=consent,
            )
        self.rel_graph = relationship_graph or RelationshipGraph(rel_db_path)
        self.intent_engine = IntentEngine(relationship_graph=self.rel_graph)
        self.ledger = ledger or Ledger(ledger_db_path)
        self._seed_initial_presences()

    def _seed_initial_presences(self) -> None:
        """Seed all 21 personas into their 3 canonical dorms if table is empty."""
        cur = self.world.con.execute("SELECT count(*) FROM persona_presence")
        if cur.fetchone()[0] == 0:
            now = self.world.clock.iso_time
            dorm_assignments = {
                # Astraea (7)
                "01_xyn_ritsuka-orchestrator": ("dorm_astraea", "Reviewing sovereign operational directive"),
                "02_xyn_yukari-requirements": ("dorm_astraea", "Analyzing acceptance criteria matrix"),
                "04_xyn_miori-designer": ("dorm_astraea", "Designing 2.5D campus architecture"),
                "06_xyn_kotone-api": ("dorm_astraea", "Validating OpenAPI REST schemas"),
                "16_xyn_kaname-release": ("dorm_astraea", "Verifying distribution manifests"),
                "17_xyn_fumika-documenter": ("dorm_astraea", "Drafting system documentation"),
                "18_xyn_yuzuki-context": ("dorm_astraea", "Preserving multi-agent working context"),
                # Hermetica (7)
                "03_xyn_fuyuka-researcher": ("dorm_hermetica", "Investigating primary source literature"),
                "08_xyn_tamaki-database": ("dorm_hermetica", "Auditing schema index performance"),
                "09_xyn_kotoha-ai": ("dorm_hermetica", "Calibrating prompt embeddings"),
                "12_xyn_mayu-debugger": ("dorm_hermetica", "Isolating runtime exception traces"),
                "13_xyn_rinne-tester": ("dorm_hermetica", "Executing regression test assertions"),
                "14_xyn_reika-auditor": ("dorm_hermetica", "Auditing maker-checker compliance"),
                "15_xyn_sae-security": ("dorm_hermetica", "Verifying threat model boundaries"),
                # Valkyrie (7)
                "05_xyn_kanade-backend": ("dorm_valkyrie", "Benchmarking asynchronous threadpool"),
                "07_xyn_hibiki-frontend": ("dorm_valkyrie", "Polishing visual canvas presentation"),
                "10_xyn_ritsuko-devops": ("dorm_valkyrie", "Monitoring CI/CD runner pipelines"),
                "11_xyn_tsumugi-integrator": ("dorm_valkyrie", "Verifying cross-system message bus"),
                "19_xyn_kiyora-cleanup": ("dorm_valkyrie", "Refactoring legacy codebase modules"),
                "20_xyn_ayumi-mobile": ("dorm_valkyrie", "Testing responsive viewport layouts"),
                "21_xyn_suzune-performance": ("dorm_valkyrie", "Profiling canvas render frame times"),
            }
            with self.world.con:
                for slug, (room_id, activity) in dorm_assignments.items():
                    self.world.con.execute(
                        "INSERT INTO persona_presence(persona_id, room_id, status, current_activity, last_moved_at, updated_at) "
                        "VALUES (?, ?, 'PRESENT', ?, ?, ?)",
                        (slug, room_id, activity, now, now),
                    )

    def step_world(self, steps: int = 1) -> Dict[str, Any]:
        """Advance world clock and advance deterministic simulation."""
        tick_event = self.world.tick(steps)
        tick_num = self.world.clock.current_tick

        # Deterministically move 1 persona across adjacent rooms on graph
        all_slugs = sorted(RoleCatalog.all_stable_ids())
        slug = get_profile_slug(all_slugs[tick_num % len(all_slugs)])
        presence = self.world.get_presence(slug)
        if presence:
            curr_room = presence["room_id"]
            room_info = ROOMS.get(curr_room)
            if room_info and room_info.adjacent_rooms:
                import random
                rng = random.Random(tick_num * 10007)
                next_room = rng.choice(sorted(list(room_info.adjacent_rooms)))
                act_catalog = {
                    "courtyard": "Walking across cobblestone plaza by fountain",
                    "shared_lounge": "Having hot green tea by the hearth",
                    "creative_studio": "Drafting conceptual blueprints at workstation",
                    "game_lounge": "Observing strategic holographic match",
                    "library_archives": "Reading historical academy archives",
                    "dorm_astraea": "Consulting sovereign academy archives",
                    "dorm_hermetica": "Studying alchemical code scripts",
                    "dorm_valkyrie": "Conducting hardware diagnostics",
                }
                new_activity = act_catalog.get(next_room, "Collaborating on academy operations")
                try:
                    self.world.move_persona(
                        persona_id=slug,
                        to_room=next_room,
                        activity=new_activity,
                        idempotency_key=f"sim-tick-{tick_num}-{slug}",
                    )
                except Exception:
                    pass

        return {
            "status": "SUCCESS",
            "current_tick": self.world.clock.current_tick,
            "iso_time": self.world.clock.iso_time,
            "tick_event": tick_event,
        }

    def get_world_state(self) -> Dict[str, Any]:
        """Return spatial layout, room graph, virtual clock, and persona presences."""
        presences: Dict[str, Any] = {}
        for stable_id in RoleCatalog.all_stable_ids():
            slug = get_profile_slug(stable_id)
            # Check presence by slug or stable_id
            p = self.world.get_presence(slug) or self.world.get_presence(stable_id)
            if p:
                p_dict = dict(p)
                p_dict["current_room"] = p["room_id"]
                p_dict["activity"] = p["current_activity"]
                presences[slug] = p_dict

        room_states = {}
        for room_id, info in ROOMS.items():
            occupants = self.world.get_room_occupants(room_id)
            room_states[room_id] = {
                "name": info.display_name,
                "is_dorm": info.is_dorm,
                "zone": "Dormitory" if info.is_dorm else "Common Area",
                "connected_rooms": list(info.adjacent_rooms),
                "occupants": occupants,
            }

        return {
            "clock": self.world.clock.to_state(),
            "world_version": self.world.world_version,
            "rooms": room_states,
            "presences": presences,
        }

    def get_world_events(self, since_version: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """Return committed world events in chronological order."""
        return self.world.get_events(since_version=since_version, limit=limit)

    def get_characters_catalog(self) -> List[Dict[str, Any]]:
        """Return all 21 personas with academy title, dorm affiliation, and canon status."""
        registry_path = Path(__file__).resolve().parents[2] / "personas" / "registry.json"
        reg_data = {}
        if registry_path.exists():
            try:
                with open(registry_path, "r", encoding="utf-8") as f:
                    for item in json.load(f):
                        reg_data[item.get("id")] = item
            except Exception:
                pass

        catalog = []
        for stable_id in sorted(RoleCatalog.all_stable_ids()):
            slug = get_profile_slug(stable_id)
            num = slug.split("_")[0]
            name = slug.split("_")[2].split("-")[0].capitalize()
            reg_id = f"XYN-{num}"
            reg_info = reg_data.get(reg_id, {})

            # Ritsuka locked to Astraea, others proposed
            if num == "01":
                dorm = "Astraea (Sovereign)"
                dorm_status = "APPROVED_CANON"
            else:
                cand = reg_info.get("dorm_candidate")
                if not cand:
                    if num in ("02", "04", "06", "16", "17", "18"):
                        cand = "Astraea"
                    elif num in ("03", "08", "09", "12", "13", "14", "15"):
                        cand = "Hermetica"
                    else:
                        cand = "Valkyrie"
                dorm = cand
                dorm_status = reg_info.get("dorm_status", "PROPOSED_NOT_APPROVED")

            catalog.append({
                "stable_id": stable_id,
                "slug": slug,
                "display_name": reg_info.get("display_name", name),
                "kanji": reg_info.get("kanji", ""),
                "kana": reg_info.get("kana", ""),
                "literal_meaning": reg_info.get("literal_meaning", ""),
                "academy_title": "XYN",
                "surname_status": "UNIDENTIFIED",
                "dorm": dorm,
                "dorm_status": dorm_status,
                "role": reg_info.get("role", RoleCatalog.get_role_description(stable_id)),
                "dna": reg_info.get("dna", []),
                "contributions": reg_info.get("contributions", []),
                "semantic_signals": reg_info.get("semantic_signals", {}),
                "voice_calibration": reg_info.get("voice_calibration", {}),
                "description": RoleCatalog.get_role_description(stable_id),
            })
        return catalog

    def get_mission_tasks(self) -> List[Dict[str, Any]]:
        """Read-only query of durable task ledger (Wave 6)."""
        return self.ledger.list_tasks()

    def get_mission_reports(self) -> List[Dict[str, Any]]:
        """Read-only query of run reports from disk (Wave 6)."""
        runs_dir = get_default_runs_dir()
        reports: List[Dict[str, Any]] = []
        if runs_dir.exists():
            for p in sorted(runs_dir.glob("*.json"), reverse=True)[:50]:
                try:
                    with open(p, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    run_id = data.get("run_id") or ""
                    evidence_id = data.get("evidence_id") or ""

                    # Exclude synthetic permanent failure test artifacts from operational report view
                    if "perm-fail" in run_id or "test-run" in p.name:
                        continue

                    # Truthful identification of 64-char SHA256 hex digest
                    def is_sha256(val: str) -> bool:
                        return len(val) == 64 and all(c in "0123456789abcdefABCDEF" for c in val)

                    sha_digest = None
                    if is_sha256(data.get("sha256", "")):
                        sha_digest = data["sha256"]
                    elif is_sha256(evidence_id):
                        sha_digest = evidence_id

                    # Extract verdict from root or nested qa_runs
                    verdict = data.get("verdict")
                    if not verdict and data.get("qa_runs"):
                        qa_list = data["qa_runs"]
                        if isinstance(qa_list, list) and len(qa_list) > 0 and isinstance(qa_list[0], dict):
                            verdict = qa_list[0].get("verdict")
                    if not verdict and data.get("status") == "SUCCESS":
                        verdict = "PASS"

                    reports.append({
                        "file_name": p.name,
                        "run_id": run_id,
                        "timestamp": data.get("timestamp"),
                        "status": data.get("status"),
                        "verdict": verdict,
                        "evidence_id": evidence_id,
                        "sha256": sha_digest,
                        "participants": data.get("participants", []),
                    })
                except Exception:
                    continue
        return reports

    def send_social_message(
        self,
        *,
        speaker: str,
        listener: str,
        room: str,
        message: str,
    ) -> Dict[str, Any]:
        """Send safe social message through Privacy-B gate and commit to world."""
        res = self.privacy.send_social_message(
            speaker=speaker,
            listener=listener,
            room=room,
            message=message,
        )
        if res["status"] != "SUCCESS":
            return res

        evt = self.world.commit_event(
            actor_id=speaker,
            event_type="SPEAK",
            room_id=room,
            visibility="public",
            participants=[speaker, listener],
            payload={"message": message, "response": res["response"]},
        )
        return {
            "status": "SUCCESS",
            "event": evt,
            "response": res["response"],
        }

    def close(self) -> None:
        """Close database resources."""
        self.world.close()
        self.memory.close()
        self.rel_graph.close()
        self.ledger.close()
