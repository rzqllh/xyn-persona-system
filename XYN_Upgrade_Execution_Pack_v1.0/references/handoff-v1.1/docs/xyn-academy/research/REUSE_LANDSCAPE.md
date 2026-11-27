# GitHub / Product Landscape for XYN Mini Dorm

**Research snapshot:** 2026-11-10. **INFERRED** candidate descriptions based on prior README/product research, not current commit-pinned audit. **UNKNOWN:** no commit SHA, license text verification, dependency/security scan, or target-repo compatibility run. Every entry is a **candidate not yet audited**; no rank such as "best" or "strong" constitutes acceptance.

| Project | URL | Relevant idea | Fit / caveat |
|---|---|---|---|
| **AI Town** (a16z) | https://github.com/a16z-infra/ai-town | characters socialize, shared world simulation, memory/search, TypeScript; MIT stated in README | **Candidate — not audited** behavioral/world reference, but Convex and built-in assumptions may not match existing XYN stack. Beware destructive table wipe instructions in README; don't execute. |
| **Hermes3D** | https://github.com/iamlukethedev/Hermes3D | live Hermes agent office; 3D + 2D pixel option, Next.js/React/R3F/Phaser; MIT listed | **Candidate — not audited** Hermes-focused operational visualization; verify adapter protocol and potential auth exposure. |
| **Claw3D** | https://github.com/iamlukethedev/Claw3D | office scene, runtime-agnostic/custom HTTP provider and Hermes adapter | **Candidate — not audited** office UX / runtime adapter reference; it does not provide the social mind on its own. |
| **Pixel Office** | https://github.com/bignutchanon/pixel-office | local transcript-derived visualization for Codex/Claude sessions | Useful for **real runtime status**; don't treat idle bubbles as generative social memory. |
| **Agent World** | https://github.com/sbenodiz/agent-world | Phaser + Django shared social world; MCP event/act loop; relationships | Relevant decoupled social-world protocols; requires security review before exposing MCP to XYN. |
| **Generative Agents / Smallville** | https://github.com/joonspk-research/generative_agents | memory streams, planning, retrieval, social emergent interactions | Academic behavioral reference; not a drop-in production runtime. |
| **Gather** | https://www.gather.town/ | spatial/proximity chat, shared rooms, presence | **Product interaction reference**, not open-source codebase to copy. |
| **Tilework** | https://github.com/guhcostan/tilework | self-hosted Gather-style pixel office, proximity media | **AGPL-3.0 (reported, NOT independently license-audited at a pinned commit): potential copyleft obligations; do not copy without license review.** LiveKit complexity also needs review. |
| **WorkAdventure** | https://github.com/workadventure/workadventure | self-hosted spatial virtual environment | Primarily real-user collaboration, not AI character psychology. |
| **OpenSouls (legacy)** | https://github.com/opensouls/opensouls | persistent character memory/mental processes/agency | Legacy reference, evaluate maintenance status before considering integration. |

## Why not blindly fork two projects?

AI Town, Hermes3D and Claw3D have distinct world-state ownership and runtime assumptions. XYN needs exactly **one authoritative world-state owner**, with explicit typed projections into visual renderers. Treat architecture patterns as references until repo inspection and compatibility tests.

## Risks from community reports

- AI Town issues can describe infinite/long social loops and prompt-injection risks in retrieved memories; treat as prompts for testing, not universal confirmed flaws.
- Claw3D/Hermes gateway ports and auth differ per release/config; a local project screenshot does not verify endpoint behavior.
- Inference quotas/model offerings change; provider selection must be measured with Japanese/Indonesian test cases, not based only on speed benchmarks.

## Suggested reuse evaluation order

1. Inspect **current existing `persona-agent-project` repo** to identify reusable simulation, adapters, schemas and UI before importing another project.
2. Review Hermes3D/Claw3D office scene/adapter seams for observability and visual assets, with license and source audits.
3. Review AI Town + academic Generative Agents for memory / event selection; prefer small compatible concepts over wholesale transplant.
4. Review Agent World for event semantics and directed relationships; no MCP server additions until owner approval.
5. Only then decide PixiJS/Phaser/React Three Fiber + persistence tech.
