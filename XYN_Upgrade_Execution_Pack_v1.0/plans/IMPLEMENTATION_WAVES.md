# Dependency-Ordered Implementation Work Packages

All waves are **planned only**. `DONE` must refer to actual verified evidence from the user's local repo; none are claimed completed by this pack.

| Wave | Prerequisite | Scope | Output | Exit / owner gate |
|---|---|---|---|---|
| 0A Preserve | Owner picks verified destination | Complete `.git`+workspace snapshot; hash/Git parity | Verified recoverable snapshot | Owner explicitly approves backup write |
| 0B Stabilize structure | Verified 0A | Resolve 399 reported deletions, long-slug aliases, tests/adapter paths | Reviewed patch, evidence-backed tests | Owner approves targeted repo changes |
| 0C Reconcile canon | Verified 0B | 21 roster, 18 reported fusion corrections, 21 surnames, adapters | Versioned canonical state / diff | Owner approves canon patch |
| 0D Governance | 0B (+ 0C where needed) | Enforce approvals at call sites, Rinne mandatory QA, evidence parsing | Negative tests + maker-checker evidence | Owner approves security/code changes |
| 1 Privacy gateway | 0D relevant controls | Tool-less Gemini outbound gate, consent, mock transport, budgets | SEC negative suite | **No live provider until gate PASS and consent scope validated** |
| 2 Deterministic World | 0A/0B, schema review | World clock, room graph, presence, idempotent event log, local persistence and recovery | Headless deterministic tests | No frontend dependency |
| 3 Social + Memory | 1 & 2 | Intent proposals, conversations, DM, subjective memory, relationship, guided evolution | Simulated multi-session fixtures | No operational tools |
| 4 Four-Character Slice | 1–3 verified | Ritsuka, Yukari, Miori, Hibiki; 3 rooms/2 channels | Real social behavior and persistence evidence | Owner examines representative logs, quota |
| 5 Visual Academy | Verified 4 | 3D isometric baseline, navigation, live chat/Observatory, placeholder avatars | Shared event UI and accessibility checks | Tech choice needs reuse audit/approval |
| 6 Operational Read-Only | Verified runtime event adapter + 0D | Mission Room reads authenticated events, no Academy dispatch | No fabricated status | Task write actions separate authorization |
| 7 Expansion | 4–6 verified & dorm decisions | Add remaining 17, three dorms, memory scale/performance | 21 persona behavior, quota and security tests | Memberships require owner ratification |

## Work-package pattern

Each wave: owner-approved scope → relevant specialists if actually available → smallest complete patch → isolated tests → Rinne independent QA → Ritsuka owner report of involved specialists/results → next approval. Never invent a PASS.

## Implementation choices not pre-approved

Next.js/React/Tailwind, React Three Fiber/Three.js, PixiJS, Python/FastAPI, SQLite schema and other dependencies are **candidates**. Reuse existing project languages and components first. No automatic installation, configuration or migration from this package.
