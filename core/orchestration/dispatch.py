"""Capacity reservation for specialist assistants within one dispatch wave."""
from __future__ import annotations

from threading import Lock

from ..routing.roster import ROSTER


class DispatchWave:
    """Hold one lead and two support slots across specialists and their assistants."""

    def __init__(self, lead: str, support: list[str]):
        if len(support) > 2 or lead in support or len(set(support)) != len(support):
            raise ValueError("A wave allows one lead and up to two distinct support specialists.")
        self.specialists = frozenset((lead, *support))
        self._reserved = set(self.specialists)
        self._claimed: dict[str, str] = {}
        self._active: dict[str, str] = {}
        self._lock = Lock()

    def claim_assistant(self, parent: str, assistant: str) -> None:
        """A specialist at depth one can reserve one child at depth two per wave."""
        with self._lock:
            if parent not in self._reserved:
                raise ValueError("Only an assigned specialist at depth one can request an assistant.")
            if parent in self._claimed:
                raise ValueError("This specialist already used their assistant slot.")
            if assistant not in ROSTER or assistant in self.specialists or assistant in self._active.values():
                raise ValueError("Choose an available specialist to assist.")
            if len(self._reserved) + len(self._active) >= 3:
                raise ValueError("Both support slots are in use.")
            self._claimed[parent] = assistant
            self._active[parent] = assistant

    def release_assistant(self, parent: str) -> None:
        with self._lock:
            del self._active[parent]

    def complete_specialist(self, profile: str) -> None:
        """Free the primary slot once its worker can no longer spawn."""
        with self._lock:
            if profile in self._active:
                raise ValueError("A specialist cannot finish while their assistant is active.")
            self._reserved.remove(profile)
