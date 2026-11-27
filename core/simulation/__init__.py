"""Simulation module: Headless multi-agent slice execution, scheduler, and 21-persona scale benchmarks."""
from .academy_scale import AcademyFullSimulation
from .scheduler import SocialScheduler
from .slice import FourCharacterSlice

__all__ = ["FourCharacterSlice", "AcademyFullSimulation", "SocialScheduler"]
