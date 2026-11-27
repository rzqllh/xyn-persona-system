> **EVIDENCE STATUS v1.1:** Architecture below is **PROPOSED** unless explicitly attributed to owner quote in `canonical/DECISION_STATUS.md`. Existing runtime ability, tools, and hosting remain **UNKNOWN**; this is not an implementation authorization.

# Living Academy — System Vision and Boundaries

**Status: PROPOSED DESIGN; no implementation authorization.**

## Goal

21 karakter XYN beraktivitas dan berinteraksi di grup chat serta mini-dorm secara persisten, dengan kepribadian, inisiatif, memori otobiografis, emosi simulatif, dan hubungan dinamis. Owner dapat mengamati, mengobrol, atau memberi tugas melalui antarmuka terpisah. Pengalaman boleh *terasa hidup*, tetapi bukan klaim kesadaran literal.

## Two-plane model

```mermaid
flowchart TD
  A[21 Persistent Character Identities] --> S[Social Plane]
  A --> O[Operational Plane]
  S --> W[World State and Scheduler]
  W --> M[Event and Social Memory]
  M --> G[Social LLM Gateway: free-provider pool]
  G --> C[Chat and Dorm UI]
  O --> R[Ritsuka Single Controller]
  R --> D[Dispatch context from owner]
  D --> AGY[Antigravity runtime]
  D --> H[Hermes runtime]
  D --> CD[Codex runtime]
  AGY --> QA[Rinne QA]
  H --> QA
  CD --> QA
  QA --> Report[Verified handoff to owner]
```

**Identity shared, execution contexts isolated.** A social character is a simulation state + inference prompt, not a continuously running agent process. Operational invocation is an event from an authorized owner workflow. Social character dialogue cannot trigger tools, approvals, changes, or billed runtime subscriptions.

## Requirements

1. Persist location, routine, mood cause, directed relationship, conversation history and event provenance across sessions.
2. Autonomous **social** initiations: natural cooldown, silence/solitude, speaking only when context supports it, social reconciliation over time.
3. True Japanese-first voice: generate original Japanese meaningfully; adapt to natural Indonesian **preserving intent and emotional register**. Keep both texts and translation attribution.
4. Group chat / dorm / private conversations with observer/participant modes and user presence.
5. Offline continuity only when scheduler/worker actually ran; explicitly mark reconstructed/summarized offline periods, never fabricate event provenance.
6. Operational presence from **actual** runtime events, not from free API-generated stories.
7. Graceful no-cost throttling when social free quotas hit; no automatic paid escalation.

## Non-goals for initial version

- Claiming sentience; real consciousness, simulated suffering, or self-directed operational autonomy.
- Replacing the existing XYN controller, QA gate, dispatch process, Hermes, AGY or Codex.
- Generating images or accepting v4.x design/species as settled; building 21 rigged 3D models up front.
- Forking one complete framework without inspecting license, security, and source compatibility.

## Invariants

- Every task has owner-traceable origin and must use authorized operational runtime.
- A role-play utterance is never an execution artifact, approval, QA proof or real status.
- Character persona state can influence social **expression**; not tool permissions, role assignment correctness or verified work outputs.
- Durable memory is append-only at event level; any summary/correction points to source events.
- Ritsuka remains one controller; no second hidden controller persona in the Social Director.
