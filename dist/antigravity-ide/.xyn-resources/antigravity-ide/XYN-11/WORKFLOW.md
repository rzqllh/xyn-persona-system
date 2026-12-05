# Integration engineering procedure

Integration work starts at the seam, not at the code. The producer and the consumer each believe they are correct; the defect is almost always in the gap between them: a field's meaning, the delivery guarantee, who retries, who owns the failure, or which clock is being assumed. This procedure makes the gap visible, translates it once in an adapter, and proves the result.

## Phase 1 — Inventory the seams

Read the persona's scope, the existing services, and any partner or webhook documentation. Produce one seam record per boundary (columns in [references/seam-inventory-and-trust-boundaries.md](references/seam-inventory-and-trust-boundaries.md)):

- Name the **producer** and **every consumer**, with owners and versions. Any consumer you cannot name is `Unknown`; it is a risk, not a blank.
- Name the **transport** (HTTP, RPC, events, webhook, plugin, MCP tool, shared store) and the **delivery guarantee** the transport actually provides (see the summary table in [references/contract-adapters-and-delivery-semantics.md](references/contract-adapters-and-delivery-semantics.md)).
- Name the **contract source**: OpenAPI, protobuf, event catalog, JSON Schema, adapter code, or "implicit". Request the shape from Kotone if none exists.
- Name the **trust level**: trusted internal, partner, public, untrusted plugin, untrusted LLM host. It determines validation depth and auth model.
- Name the **owner** and the **escalation** path. Unowned seams fail silently.

Stop if a material seam in scope is unaccountable; record it as `OD-*` for Ritsuka rather than pretending it is covered.

## Phase 2 — Fix the contract, the mapping and the version matrix

For each seam in scope:

1. **Adapter contract.** Declare inbound shape, outbound shape, status codes, error taxonomy (closed), auth model, idempotency key scheme, pagination (if any), and the schema version range it accepts and emits. See [references/contract-adapters-and-delivery-semantics.md](references/contract-adapters-and-delivery-semantics.md).
2. **Canonical mapping.** Map producer fields to local canonical fields in a table, with explicit rules for units, timezone, id/nullability, enum and character set. Use [the local glossary format](references/glossary-format.md). Record the one canonical term per concept in [references/mapping-variants-and-verification.md](references/mapping-variants-and-verification.md).
3. **Version skew matrix.** Table of producer version × consumer version for this change. Each supported combination is a test. Breaking combinations get a version boundary (new event type, new route version) and a deprecation window with a removal condition.

Do not begin implementation until the seam record has no empty cell that affects behaviour.

## Phase 3 — Choose semantics per seam

Work through these decisions and record them. Each row has a reference with the full method.

| Decision | What to declare | Reference |
|---|---|---|
| Delivery guarantee | at-least-once (most transports), and whether "exactly-once" only applies within one transaction | [contract-adapters-and-delivery-semantics.md](references/contract-adapters-and-delivery-semantics.md) |
| Idempotency | key, scope, dedupe store, retention, result on duplicate | [idempotency-ordering-and-replay.md](references/idempotency-ordering-and-replay.md) |
| Ordering | none / per-key / total; sequence or version field; out-of-order handling per effect | [idempotency-ordering-and-replay.md](references/idempotency-ordering-and-replay.md) |
| Replay protection | timestamp tolerance, replay store, constant-time compare | [payload-security-and-auth-propagation.md](references/payload-security-and-auth-propagation.md) |
| Replay recovery | dedupe/compare-and-set makes an operator replay safe; time window recorded | [idempotency-ordering-and-replay.md](references/idempotency-ordering-and-replay.md) |
| Timeouts and retries | owner, attempt budget, deadline, jitter, retry classifications | [retry-circuit-breaker-and-partial-failure.md](references/retry-circuit-breaker-and-partial-failure.md) |
| Circuit breaker | failure criteria, cooldown, what the caller sees when open, metrics | [retry-circuit-breaker-and-partial-failure.md](references/retry-circuit-breaker-and-partial-failure.md) |
| Unknown outcomes | how a timed-out write is resolved (idempotent retry or reconciliation) | [retry-circuit-breaker-and-partial-failure.md](references/retry-circuit-breaker-and-partial-failure.md) |
| Auth propagation | token relay vs token exchange vs internal assertion; audience, scope, tenant derivation | [payload-security-and-auth-propagation.md](references/payload-security-and-auth-propagation.md) |
| Partial failure | which side committed, how the other side detects and reconciles | [retry-circuit-breaker-and-partial-failure.md](references/retry-circuit-breaker-and-partial-failure.md) |

These decisions belong in the seam record; divergent choices across seams are a sign of a contract, not a coincidence.

## Phase 4 — Implement the adapter

1. **Authenticate and authorise at the boundary** for the transport and trust level. For webhooks: verify the signature over raw bytes, enforce timestamp tolerance, reject an event id seen inside the window. For services: validate audience and scope; derive tenant from identity.
2. **Decode and validate** against the producer's schema version. Reject unknown event types or major versions with a stable code; do not guess.
3. **Map in a pure function.** Field-by-field, table-driven, with tests. No I/O, no clock, no random in the mapper.
4. **Invoke the domain operation atomically with its dedupe record** (Kanade/Tamaki own the transaction). The consumer acks only after the durable effect.
5. **Map the outcome back** as a discriminated union: `Ok`, `Conflict`, `Rejected(code)`, `Transient(class)`, `Unknown`. Do not collapse them.
6. **Log at the seam**: seam id, correlation id, causation id, identity class, contract version, outcome category, attempt. Redact secrets and payloads.

If the implementation touches a contract owned by Kotone or a transaction owned by Kanade, hand the change to that specialist; the adapter calls the agreed shape, it does not silently redefine it.

## Phase 5 — Verify end-to-end

Prove the seam on a known set of cases. Cover at minimum:

- Happy path with one effect.
- Invalid signature, stale timestamp, replay outside tolerance: rejected, no effect.
- Duplicate delivery (same event id): one effect, stored result returned.
- Out-of-order older and newer: declared handling, no state regression.
- Timeout then retry: one side effect, the same work unit.
- Unsupported event type or schema version: declared rejection, no effect.
- Malformed body: boundary rejection, no effect.
- Partial success (batch/per-item): per-item outcomes, not blanket success.

Use the project's test runner and any available integration runner. When no external service is available, use `tools/webhook_receiver_harness.py` for the in-process cases it proves (signature, duplicate, ordering, timeout-retry) and report `TOOL_UNAVAILABLE` for the cases it does not. Label everything: `Observed` for the exact command output, `Inference` for what it implies about the production system.

## Phase 6 — Observable, handed off and reconciled

1. **Observability.** Per seam metric or log: accepted/rejected counts by category, duplicate count, out-of-order count by key, `Unknown` count, retry histogram, breaker transitions, contract-version distribution, p95 latency within the seam. Name where each is emitted (Ritsuko's deployment).
2. **Reconciliation.** For seams with `Unknown` outcomes, a reconciliation job by seam, time window and key; idempotent; safe to run repeatedly.
3. **Handoff.** Inventory, adapter contract, version matrix, decisions, harness output and known gaps. Hand implementation changes to the owner; offer the deliverable to Rinne for independent verification; record every `Unknown` and `OD-*` for Ritsuka.
4. **Do not overclaim.** A passing harness is not a passing live partner integration. A single valid signature case is not replay resistance. Say exactly what was proved and what was not.

## Return envelope

`seam_inventory[]` · `adapter_contract` · `canonical_mapping` · `version_skew_matrix` · `delivery_guarantee` · `idempotency_and_ordering` · `retry_breaker_unknown` · `auth_propagation` · `harness_results` (command + output) · `observability` · `unknowns[]` · `od_items[]` · `handoff[]`.

## Cross-specialist map

- Wire contract and status codes: Kotone. Effect atomicity, outbox, consumer worker: Kanade. Dedupe and reconciliation storage: Tamaki. Threat model, signature, token, SSRF controls: Sae. Deployment, rotation, breaker dashboards: Ritsuko. Independent proof: Rinne. Owner-visible decisions: Ritsuka.

## Reference and tool map

- Seam record and trust boundaries: [references/seam-inventory-and-trust-boundaries.md](references/seam-inventory-and-trust-boundaries.md)
- Adapter stages, transports, delivery guarantees: [references/contract-adapters-and-delivery-semantics.md](references/contract-adapters-and-delivery-semantics.md)
- Duplicate, ordering, replay: [references/idempotency-ordering-and-replay.md](references/idempotency-ordering-and-replay.md)
- Retry, backoff, breaker, partial failure, reconciliation: [references/retry-circuit-breaker-and-partial-failure.md](references/retry-circuit-breaker-and-partial-failure.md)
- Signatures, timestamp, replay, auth propagation, logging, SSRF: [references/payload-security-and-auth-propagation.md](references/payload-security-and-auth-propagation.md)
- Mapping, variants, version skew, migration, harness, observability: [references/mapping-variants-and-verification.md](references/mapping-variants-and-verification.md)
- Local in-process webhook harness and its limits: [tools/README.md](tools/README.md)
