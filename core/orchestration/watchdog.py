"""Evidence-based monitoring for child runs with an exact host run ID."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from threading import RLock
from typing import Callable

from ..evidence.ledger import Ledger
from ..routing.roster import CONTROLLER


@dataclass(frozen=True)
class Observation:
    observed_at: float
    running: bool | None
    output_bytes: int | None = None
    heartbeat: str | None = None
    cpu_seconds: float | None = None
    io_bytes: int | None = None
    active_children: bool | None = None
    exit_code: int | None = None
    error: str | None = None


class ChildWatchdog:
    """Require interval-separated idle observations before permitting cancellation."""

    def __init__(self, ledger: Ledger, interval: float = 30, idle_intervals: int = 4):
        if interval <= 0 or idle_intervals < 2:
            raise ValueError("Use at least two positive observation intervals.")
        self.ledger = ledger
        self.interval = interval
        self.idle_intervals = idle_intervals
        self._active: dict[str, tuple[str, Observation, str, int]] = {}
        self._cancelled: set[str] = set()
        self._lock = RLock()

    def observe(self, task_id: str, run_id: str, sample: Observation) -> str:
        if not run_id or not task_id:
            raise ValueError("An exact task ID and child run ID are required.")
        with self._lock:
            previous = self._active.get(run_id)
            if previous and (previous[0] != task_id or sample.observed_at <= previous[1].observed_at):
                raise ValueError("Child observation does not match the recorded run or time order.")
            state, quiet = self._classify(sample, previous)
            detail = {"run_id": run_id, "state": state, "idle_intervals": quiet, **asdict(sample)}
            self.ledger.record_event(task_id, CONTROLLER, "CHILD_OBSERVED", json.dumps(detail), run_id)
            self._active[run_id] = task_id, sample, state, quiet
            return state

    def _classify(
        self, sample: Observation, previous: tuple[str, Observation, str, int] | None
    ) -> tuple[str, int]:
        if sample.error or sample.exit_code not in (0, None):
            return "ERROR", 0
        if sample.exit_code == 0:
            return "COMPLETED", 0
        if sample.running is not True:
            return "UNKNOWN", 0
        if previous is None or previous[1].running is not True:
            return "RUNNING", 0
        prior = previous[1]
        progress = tuple(
            (getattr(prior, field), getattr(sample, field))
            for field in ("output_bytes", "heartbeat", "cpu_seconds", "io_bytes")
        )
        if sample.active_children or any(a != b for a, b in progress if a is not None and b is not None):
            return "IN_PROGRESS", 0
        if sample.active_children is not False or prior.active_children is not False:
            return "RUNNING", 0
        if any((a is None) != (b is None) for a, b in progress):
            return "RUNNING", 0
        if not any(a is not None and b is not None for a, b in progress):
            return "RUNNING", 0
        if sample.observed_at - prior.observed_at < self.interval:
            return ("STALLED" if previous[2] == "STALLED" else "RUNNING"), previous[3]
        quiet = previous[3] + 1
        return ("STALLED" if quiet >= self.idle_intervals else "RUNNING"), quiet

    def cancel(
        self, run_id: str, reason: str, *,
        observe_exact_run: Callable[[str], Observation],
        cancel_exact_run: Callable[[str], None],
        owner_requested: bool = False,
    ) -> None:
        """Authorize a host cancellation and record both the request and outcome."""
        with self._lock:
            entry = self._active.get(run_id)
            if not entry or run_id in self._cancelled or not reason.strip():
                raise ValueError("Cancellation requires a known run and a documented reason.")
            task_id, _, state, _ = entry
            if state != "STALLED" and not owner_requested:
                raise ValueError("Cancellation requires stall evidence or an explicit owner request.")
            sample = observe_exact_run(run_id)
            state = self.observe(task_id, run_id, sample)
            if sample.running is not True or state in {"ERROR", "COMPLETED"}:
                raise ValueError("No active child was observed for this run.")
            if state != "STALLED" and not owner_requested:
                raise ValueError("Cancellation requires stall evidence or an explicit owner request.")
            authorization = "owner request" if owner_requested else "confirmed stall"
            self.ledger.record_event(task_id, CONTROLLER, "CHILD_CANCEL_REQUESTED", f"{authorization}: {reason}", run_id)
            self._cancelled.add(run_id)
        try:
            cancel_exact_run(run_id)
        except Exception:
            with self._lock:
                self._cancelled.remove(run_id)
                self.ledger.record_event(task_id, CONTROLLER, "CHILD_CANCEL_FAILED", reason, run_id)
            raise
        self.ledger.record_event(task_id, CONTROLLER, "CHILD_CANCELLED", reason, run_id)

    def status(self) -> list[dict]:
        with self._lock:
            return [
                {
                    "task_id": task_id, "run_id": run_id, "state": state,
                    "idle_intervals": quiet, "last_observation": asdict(sample),
                    "cancellation_requested": run_id in self._cancelled,
                }
                for run_id, (task_id, sample, state, quiet) in self._active.items()
            ]
