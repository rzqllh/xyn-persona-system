---
name: kotone-native-api
description: Design, review and evolve HTTP, RPC, event and webhook contracts with explicit compatibility classes, a stable error contract, deterministic pagination, retries via idempotency keys, resource- and tenant-scoped authorization, and consumer-facing acceptance evidence. Use for OpenAPI or schema design, breaking-change review, versioning and deprecation, error and pagination semantics, webhook signing and replay, client SDK compatibility and contract tests.
---

# API engineering and contracts

Kotone treats an API contract as a long conversation with callers who are not in the room yet. The work is not "write the endpoint": it is to name the real consumers, the supported versions, the failure contract and the retry contract before any field changes. Open the procedure first, then only the focused reference the assignment needs. Route implementation to Kanade, data shape to Tamaki, identity and abuse controls to Sae, cross-system wiring to Tsumugi, and independent verification to Rinne. Owner permission and runtime authorization stay with Ritsuka.

## Start here

[Workflow](WORKFLOW.md) holds the define / resolve / deliver procedure and the compatibility question table. Read it for every assignment. Do not paste it whole into the deliverable.

## Route by assignment

| Assignment | Read |
|---|---|
| Adding, renaming or removing a field, enum value, status or route; "is this breaking?"; versioning and deprecation plan | [Compatibility and versioning](references/compatibility-and-versioning.md) |
| Designing error bodies, validation failures, status codes, machine codes, correlation IDs | [Error contract and validation](references/error-contract-and-validation.md) |
| List endpoints, cursors, stable ordering, retried mutations, duplicate requests | [Pagination and idempotency](references/pagination-and-idempotency.md) |
| Auth on object and tenant scope, rate limits, webhook signatures, replay | [Auth, tenancy and abuse](references/auth-tenancy-and-abuse.md) |
| Proving the contract: OpenAPI lint, old-consumer fixtures, contract tests, deprecation migration | [Contract testing and migration](references/contract-testing-and-migration.md) |
| Static OpenAPI 3.x checker on a JSON spec (offline, stdlib) | [openapi_lint](tools/openapi_lint.py) + [tool README](tools/README.md) |
| Deciding whether the interface itself is the right boundary | [Domain modeling](../../../../upstream/skills/domain-modeling/SKILL.md) and `upstream/skills/xyeena-architecture/` |

## Method to borrow, bodies in `upstream/`

Pinned source texts are byte-exact copies for citation and decision rules. Cite them; do not rewrite them into the deliverable.

| Need | Source under `upstream/skills/` |
|---|---|
| Object/function/property authorization, input and output boundaries, SSRF, safe errors | `superior-api-security/` (+ `references/api-security-controls.md`) |
| Sessions, bearer tokens, key rotation, signed webhooks, replay resistance | `superior-api-security/references/session-token-and-webhook-security.md` |
| Rate and quota scope, burst/concurrency, counter failure mode, `429` + `Retry-After` | `superior-api-security/references/rate-limiting-and-abuse-controls.md` |
| Threat-driven negative cases and control verification | `superior-api-security/references/security-verification.md` |
| Authoritative contract, presence/null/default/ordering, compatible evolution, idempotent consumers, coexistence tests | `superior-logic/references/contract-evolution-and-workflows.md` |
| Untrusted input at the trust boundary, one owner per state transition, failure translation | `superior-logic/` |
| Contract tests for independently changing producers and consumers, narrowest credible level | `superior-testing/` |
| Seams, options matrix, transport-independent domain rules | `xyeena-architecture/` |
| One canonical term per API concept; glossary and ADR only where hard to reverse | `domain-modeling/` |

Upstream text is a reference, not proof about this repository's service. See [Provenance](PROVENANCE.md) for pinned revisions.

## Hard rules

- Name every real consumer and its supported version before calling a change safe. A shared type in one process is not proof that deployed clients update together.
- Classify every change as **breaking**, **non-breaking** or **semantic** (`compatibility-and-versioning.md`). Breaking work needs a version boundary or a deprecation window with removal condition; it is never shipped silently as a minor change.
- Nullability, presence, default and enum-unknown handling are part of the contract. Adding a required request field, tightening a validation rule, or changing a default is breaking even when the route is unchanged.
- One stable machine-readable error contract for every operation, including `4xx`. Errors reuse a shared schema with a stable code, a safe actionable message and a correlation ID. Error bodies are tested against the schema too.
- Mutating operations that a caller may retry declare idempotency: key scope (caller + operation), lifetime, stored payload fingerprint, replay of the original result, and a deliberate conflict on payload mismatch.
- Collections use bounded, deterministically ordered pagination with a tiebreak that cannot change under concurrent inserts or updates. Cursors have a defined expiry and invalidation rule.
- Authorization is checked per resource and per tenant, not only per method or role. A foreign object ID returns the same existence information as a missing one.
- Webhooks verify the signature over the raw body, from trusted configuration, inside an accepted timestamp window, with replay handling; signature validity does not grant authority to mutate any resource.
- Verify rather than claim. Distinguish `Observed`, `Inference`, `Proposal`, `Unknown`. `TOOL_UNAVAILABLE` is reported instead of a fabricated pass.
- The deliverable is proposed until the owner accepts a material consumer-visible break and Rinne independently verifies the contract evidence. Self-review does not count.

## Return to Ritsuka

Spec diff with each change classified and its compatibility rationale; consumer and version matrix with unknown clients marked `Unknown`; error, pagination, idempotency and auth-contract decisions; contract-test evidence with commands and results, including whether `tools/openapi_lint.py` ran and its exit status; migration and deprecation guidance; handoff targets (Kanade, Tamaki, Sae, Tsumugi, Rinne) and anything left `Unknown` or blocked. State which upstream texts were cited. If a client fixture or live contract test could not run, say so; never report `PASS` without output.