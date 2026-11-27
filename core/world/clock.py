"""Deterministic Virtual World Clock for XYN Living Academy.

Maintains simulated time progression, tick intervals, and time-of-day phases
without wall-clock drift or dependency on client browsers.
"""
from __future__ import annotations

import datetime as dt
from typing import Dict, Tuple


class TimeOfDay:
    MORNING = "MORNING"         # 06:00 - 11:59
    AFTERNOON = "AFTERNOON"     # 12:00 - 17:59
    EVENING = "EVENING"         # 18:00 - 22:59
    QUIET_HOURS = "QUIET_HOURS" # 23:00 - 05:59


class VirtualClock:
    """Deterministic step-based world clock."""

    def __init__(
        self,
        *,
        start_time: str = "2026-11-12T08:00:00Z",
        minutes_per_tick: int = 5,
        current_tick: int = 0,
    ):
        self.base_time = dt.datetime.fromisoformat(start_time.replace("Z", "+00:00"))
        self.minutes_per_tick = minutes_per_tick
        self.current_tick = current_tick

    @property
    def current_time(self) -> dt.datetime:
        delta = dt.timedelta(minutes=self.current_tick * self.minutes_per_tick)
        return self.base_time + delta

    @property
    def iso_time(self) -> str:
        return self.current_time.strftime("%Y-%m-%dT%H:%M:%SZ")

    @property
    def time_of_day(self) -> str:
        hour = self.current_time.hour
        if 6 <= hour < 12:
            return TimeOfDay.MORNING
        elif 12 <= hour < 18:
            return TimeOfDay.AFTERNOON
        elif 18 <= hour < 23:
            return TimeOfDay.EVENING
        else:
            return TimeOfDay.QUIET_HOURS

    @property
    def is_quiet_hours(self) -> bool:
        return self.time_of_day == TimeOfDay.QUIET_HOURS

    def tick(self, steps: int = 1) -> str:
        """Advance virtual clock by N ticks and return the new ISO timestamp."""
        self.current_tick += steps
        return self.iso_time

    def to_state(self) -> Dict[str, Any]:
        return {
            "start_time": self.base_time.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "minutes_per_tick": self.minutes_per_tick,
            "current_tick": self.current_tick,
            "iso_time": self.iso_time,
            "time_of_day": self.time_of_day,
        }

    @classmethod
    def from_state(cls, data: Dict[str, Any]) -> VirtualClock:
        return cls(
            start_time=data["start_time"],
            minutes_per_tick=data.get("minutes_per_tick", 5),
            current_tick=data.get("current_tick", 0),
        )
