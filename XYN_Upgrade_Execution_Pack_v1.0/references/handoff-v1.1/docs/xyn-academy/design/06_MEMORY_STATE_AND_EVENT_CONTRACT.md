# Persistence, World Events and Memory — Proposed Data Contract

A database choice (Supabase/Postgres/Convex/SQLite) is **not approved**. This is a semantic schema to support later design.

## Logical entities

| Entity | Minimum fields | Data handling |
|---|---|---|
| `characters` | stable id, display name, dorm proposal/status, fusion provenance ref, personality version | Immutable IDs, versioned identity |
| `world_locations` | location id, name, zone/dorm, permitted activities | Shared authoritative world |
| `character_presence` | character id, location, activity, state timestamp, state version | Only scheduler/runtime owns update |
| `world_events` | event id, timestamp, actors, targets, origin, event type, correlation id, payload, visibility | Append-only primary ledger, idempotency |
| `chat_messages` | message id, speaker, channel, jp text, id translation, model/provider metadata, social event id | Append-only, link social and text |
| `emotional_states` | character, mood components, source event ids, recorded at | Versioned snapshot + causality |
| `relationship_edges` | from id, to id, trust/comfort/affinity/tension, evidence ids, updated_at | Directed, no forced symmetry |
| `memory_items` | character, source_event_ids, perspective, importance, subjective interpretation, retrieval tags | Memory isn't authority/instruction |
| `social_llm_usage` | provider, model, day, requests/tokens, errors, free eligibility | Budget enforcement; no secrets |
| `task_runtime_events` | task id, runtime id, canonical status, evidence_ref (nullable), observation_method, trust_level, timestamp, owner authorization ref (if any) | Separated trust domain |

## Canonical task status and runtime evidence — PROPOSED, not active API

**PROPOSED canonical enum:** `queued`, `running`, `waiting_approval`, `qa_running`, `completed_verified`, `failed`, `blocked`. No other task-status spellings are canonical inside this documentation. This is a model for future adapters, not a claim that AGY/Hermes/Codex natively emits these exact strings.

| Canonical status | Admissibility condition |
|---|---|
| `queued` | authorized task registered; no execution implied |
| `running` | runtime execution observed via verified adapter, not social prediction |
| `waiting_approval` | runtime/owner gate needs owner authorization |
| `qa_running` | actual QA action observed; not inferred from Rinne's social dialogue |
| `completed_verified` | evidence-backed completion with required QA; never infer from a model message alone |
| `failed` | observed failure reported by trusted runtime source |
| `blocked` | necessary permission, runtime capability or evidence unavailable |

**VERIFIED document mismatch resolved by canonical mapping** (previous docs versions): `design/04`: `queued`→`queued`, `running`→`running`, `waiting_approval`→`waiting_approval`, `failed`→`failed`, `completed_verified`→`completed_verified`; `design/05`: `task_queued`→`queued`, `task_running`→`running`, `awaiting_owner`→`waiting_approval`, `qa_running`→`qa_running`, `verified`→`completed_verified`, `blocked`→`blocked`.

**PROPOSED internal envelope:** `TaskEvent { id, task_id, runtime_id, status, timestamp, evidence_ref?, observation_method, trust_level, actor_id, correlation_id }`. Trust levels `unverified`, `observed_local`, `integrity_hashed`, `cryptographically_attested` are documentation classifications, **not** claims that any adapter supports signing. `completed_verified` may only be set when the operational verification policy has evidence and QA; hash alone doesn't attest to a runtime identity.

**UNKNOWN / BLOCKED per-runtime:** no specific AGY, Hermes or Codex task events, signatures, authenticated webhooks, logs or verified local artifacts were tested in this pack. See `design/04_TASK_RUNTIME_DISPATCH.md` for the per-runtime trust matrix. Until a capability is verified, do not show `operational_observed` as a fact or a signed status.

## Flow

- Scheduler commits event intent, generates optional dialogue, verifies outputs, commits `chat_messages`/`world_events`, derives snapshots. On failure, don't commit a fictitious successful dialogue.
- Store durable event source before deriving interpretation; memory summary has `source_event_ids` and may be recomputed.
- Every state mutation requires `expected_version`; handle races and repeat retries gracefully.
- Provider-generated "reason" is proposed appraisal; validator rejects unsupported claims about real tasks/permissions.
- Keep consent/retention, backup, export, correction and deletion workflows explicit before onboarding private user data.
- Offline periods: event processing must be observable. No fake backdated conversations unless labeled as *narrative reconstruction*.
- Don't store API secrets, browser auth tokens, private project contents, or operational logs in social memory or provider prompts.

## Suggested quality metrics (targets TBD)

- Contradictions per 100 conversation turns; repetitive exchanges; social continuity after restart; invalid state mutation attempts; ungrounded autobiographical recalls.
- Provider request usage/cost; response latency; Japanese style fidelity and Indonesian semantic fidelity.
- Zero unauthorized task dispatches from social context; zero successful QA/verdict mutations from social memory.
