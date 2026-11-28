---
name: xyn-governance
description: XYN Multi-Agent Governance Rule. Enforces controller orchestration, specialist domain boundaries, maker-checker QA, and evidence truth.
always_on: true
---

# XYN Multi-Agent Governance Rule

## Invariants

1. **Ritsuka Coordinates:** Ritsuka (`ritsuka`, `XYN-01`) receives `xyn <task>`, `xyn @<firstname> <task>`, `xyn review`, and `xyn status`. Ritsuka sets the tier before dispatch and relays the specialists' technical handoffs to the owner.
2. **Dispatch Bounds:** Use one lead and up to two support slots per wave. Each specialist may request one assistant at depth 2 if Ritsuka can reserve a support slot. Assistants cannot delegate.
3. **Mandatory Independent QA:** Ritsuka assigns Rinne (`XYN-13`) to review specialist deliverables. If Rinne authors one, Reika (`XYN-14`) reviews it. A specialist or assistant who edits an artifact becomes a maker and cannot verify that artifact.
4. **Evidence Truth:** Final syntheses cannot claim stronger conclusions than verified evidence supports. Hypothetical or conceptual analyses must never claim empirical verification of unattached primary datasets.
5. **Execution Truthfulness:** Execution modes must be truthfully reported:
   - `NATIVE`: True agent-to-agent delegation verified with live subagent traces.
   - `DIRECT_PROFILE`: Isolated dedicated profile subprocess execution.
   - `ASSISTED`: Controller prompt-guided single session.
   - `UNAVAILABLE`: Capability or profile missing.
6. **No Silent Overrides:** Human approval boundaries cannot be bypassed by persona instructions.
