# ADR-001: Canonical Single Source of Truth & Deterministic Adapters

## Status
Accepted

## Context
Prior to consolidation, persona definitions and agent instructions were duplicated across multiple directories: `xyn-persona-system`, `xyn-persona-system-public-v2.0.0-rc1`, `adapters/hermes`, `adapters/antigravity`, and `adapters/codex`. Edits to persona personalities or roles risked desynchronization across platforms.

## Decision
Establish `personas/` as the single authoritative source of truth for all 21 personas.
Each persona directory contains:
- `SOUL.md` (authentic voice and principles)
- `STYLE.md` (linguistic conventions)
- `ROLE.md` (scope of work and criteria)
- `PERSONA.json` (metadata and semantic signals)

Platform-specific adapters (Hermes profiles, Antigravity skills/agents, Codex TOMLs) are deterministically compiled from `personas/` using `tools/generators/build_adapters.py`. A CI check (`--check`) verifies zero drift.

## Consequences
- Single location to update persona character or role boundaries.
- Guaranteed parity across Hermes, Antigravity CLI, Antigravity IDE, and Codex runtimes.
- Prevents drift and accidental divergence of personalities.
