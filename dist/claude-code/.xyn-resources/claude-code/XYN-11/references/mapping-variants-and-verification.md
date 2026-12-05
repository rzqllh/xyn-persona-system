# Data mapping, version skew, migration and verification

Two systems rarely agree on what a field means. The integration has to name the gap, translate it explicitly, and prove that both ends still agree during a change. This reference covers the canonical-term mapping that ties seams together, the variants of "the same field", schema and version skew, migration of an existing integration, and the end-to-end harness and seam observability that turn claims into evidence.

## Data mapping and canonical terms

A seam has two vocabularies. Producers speak theirs; consumers speak theirs. The adapter translates between them, and a glossary pins the meaning.

Use the local [glossary format](glossary-format.md). Maintain one glossary entry per cross-seam concept. Do not let "invoice", "order", "charge", "payment" and "billing" each carry their own meaning silently.

| Concept | Producer term | Consumer term | Canonical meaning | Notes |
|---|---|---|---|---|
| Invoice | `invoice` | `bill` | A billing document issued to a payer | id is producer-side; do not conflate with charge |
| Payment | `payment` | `charge` | A movement of money for one or more invoices | one payment can cover multiple invoices |
| User | `user` | `account` | The authenticated actor | account is per tenant, user is per identity provider |

The mapping table is the contract of the adapter's pure mapping function. Every table-driven test derives from it.

## Variants of "the same field"

Most integration bugs are about variants, not missing fields.

| Variant | Example | Action |
|---|---|---|
| Different type | `amount: "1200"` vs `amount: 1200` | Coerce at the adapter; validate after; test both |
| Different units | `amount: 1200` (minor) vs `amount: 12.00` (major) | Declare canonical unit in field name (`amount_minor`); convert at adapter |
| Different time format | ISO 8601 string vs epoch milliseconds | Canonicalise to RFC 3339 with offset; never assume a timezone |
| Different timezone | `2026-11-30 10:00` with no offset | Reject; require offset. Treat "local time" as under-specified |
| Different id format | UUID vs integer vs prefixed string | Validate; preserve opaquely; never parse as business meaning |
| Different nullability | `null` vs absent | Treat separately; see Kotone's `compatibility-and-versioning.md` |
| Different enumeration | `PAID` vs `settled` | Map in a single table; test unknown fallback |
| Different charset | UTF-8 vs latin-1 | Declare UTF-8 everywhere; reject other charsets at the boundary |
| Different case | `USD` vs `usd` | Normalise once, in the adapter, never deep in the consumer |
| Different pagination | offset vs cursor | Each consumer knows its transport; adapter normalises if it bridges |

## Schema and version skew across systems

When two systems change on different schedules, you will run skewed versions. The integration must remain correct for the supported skew matrix, not only for "latest on both sides".

### Declare the skew matrix

| Producer version | Consumer version | Supported? | Evidence |
|---|---|---|---|
| `event@v1` | `handler@v1` | Supported (current) | Tested now |
| `event@v1` | `handler@v2` | Supported | Old-consumer fixture |
| `event@v2` | `handler@v1` | Supported if v2 is additive; not if breaking | Compatibility class |
| `event@v2` | `handler@v2` | Supported (future) | Tested when shipped |

Each cell that says "Supported" must have a test. Each "breaking" cell must have a version boundary or a deprecation plan. See Kotone's `compatibility-and-versioning.md` for the classification of changes. The integration adds the *coexistence* dimension: which producer version is running while which consumer version runs.

### Schema migration on an event or webhook

An event or webhook schema evolves over time, and consumers on the bus are not restarted at the same instant. The sequence:

1. **Additive producer change.** New optional field or open-enum value. Consumers tolerate unknown fields and unknown values. No new major version.
2. **Transitive addition.** Both versions coexist; old consumers keep working.
3. **Behavioural change that consumers can detect.** Add a new field alongside the old (for example `status` and `status_v2`); consumers move to the new field when ready.
4. **Removal.** Only after the last old consumer is upgraded or proven tolerant. Requires a version boundary (new event type or major) or a deprecation window with the removal date recorded in the seam.

For a breaking change on a bus, publish a **new event type** (`invoice.paid.v2`) rather than mutating `invoice.paid`. This gives consumers a separate subscription and a clean coexistence window. Topic versioning duplicates events; field-level additive change avoids that. Choose once per integration and record why.

## When two schemas must share one canonical representation

Sometimes an adapter feeds two downstream consumers with different shapes. Do not present the union as one contract:

- If the union is the *canonical* domain term, the adapter translates once and each consumer derives from the canonical.
- If both consumers genuinely need different shapes, build an explicit per-consumer adapter from the canonical. Each per-consumer adapter is a separate seam record.
- Never expose a "merged" shape whose fields are "present if caller X". That is two contracts in one, and inevitable drift.

## Migration of an existing integration

Integrations are upgraded in place because both sides are in production. The safety pattern is:

1. **Inventarise existing seams** with the record from [seam-inventory-and-trust-boundaries.md](seam-inventory-and-trust-boundaries.md). Any seam without a recorded owner is `Unknown`.
2. **Expand.** Add the new path/shape/version alongside the old. Both are live. Test both.
3. **Dual-write or dual-publish if required.** Only where the change is a send-and-forget event and you cannot control consumers' timing. Dual-write creates two sources of truth; record the source of truth and the reconciliation for each.
4. **Migrate consumers.** Kotone's `contract-testing-and-migration.md` gives the old-consumer fixture and deprecation sequence. From the integrator's view, every old consumer must be named, owned, and given a target removal date.
5. **Contract.** Remove the old shape only after the coexistence test and the old-consumer fixture both pass against the new state, and after Rinne has verified the evidence.
6. **Record the seam change** in the seam inventory: who was on the old shape, when they moved, when the old shape was removed, and the residual risk (for example a consumer whose identity is still `Unknown`).

### Migration of a partner integration

When the partner is outside the repo:

- **Contract handshake.** Both sides sign (in the seam record) which version, which fields and which delivery guarantee. Do not rely on prose in a ticket.
- **Sandbox first.** The partner environment is not the production environment. Record which environment tests ran in.
- **Parallel run.** Both old and new path live for a defined window, with a switch and a rollback trigger.
- **Reconciliation before cut-over.** For money or state movements, compare both sides' view of a sample of records before removing the old path.

## End-to-end verification harness

Unit testing the mapper is necessary and not sufficient. The seam needs an end-to-end test on a known set of cases, exercised with a known set of inputs, and compared to a known set of expected effects.

| Case | What to prove |
|---|---|
| Happy path | One valid delivery yields exactly one effect with expected state |
| Signature invalid | Rejected before any effect |
| Stale timestamp | Rejected with the same response as signature invalid; no effect |
| Replayed past tolerance | Rejected; no new effect |
| Duplicate identical | One effect; stored result returned on the second |
| Out-of-order older | Ignored or recorded per policy; no regression |
| Out-of-order newer with gap | Buffered, rejected or handled per policy; no silent loss |
| Timeout then retry | One effect; the retry is the same unit of work |
| Permanent rejection | No effect; the error category is preserved |
| Unsupported event type / version | `422` (or the declared response); no effect |
| Malformed body | Boundary rejects; no effect |
| Partial success | Per-item outcomes, not a blanket `2xx` |

A runnable example of the first eight cases is in `tools/webhook_receiver_harness.py` (in-process, no network). See [tools/README.md](../tools/README.md) for exactly what it does and does not prove.

### Harness design principles

- **Deterministic time.** Inject the clock. Tests that sleep to force expiry are slow and flaky.
- **Observable effects.** Count effects at the store level, not at handler calls. A handler that calls an external service must be faked.
- **Table-driven expected results.** Each case names the request and the expected effect count.
- **PASS/FAIL output that a human can read and a CI can parse.** The local tool prints a fixed table.
- **No external services.** A harness that requires the real bus is not runnable in CI and becomes `NOT_TESTED`.

### Seam observability

What the seam must expose in production so that failure is visible before the operator is paged:

| Metric / log | Per seam | Why |
|---|---|---|
| Accepted count, rejected count by category | yes | Detect signature failures, schema drift, abuse |
| Duplicate count (idempotent replays) | yes | Detect producer retry storms |
| Out-of-order count by key | yes | Detect producer concurrency or key choice errors |
| Unknown outcome count | yes | These require operator reconciliation |
| Retry attempt histogram and budget exhaustion | yes | Detect backoff too short or too long |
| Circuit breaker state transitions | yes | Detect a partner degrading |
| Contract version distribution | yes | Observe skew over time; proves migrations |
| p95 processing latency within the seam | yes | Detect consumer bottleneck separately from producer latency |

## Acceptance for an integration deliverable

The integration deliverable is accepted only when:

1. The seam inventory names every boundary in scope, with owners.
2. The adapter contract has a mapping table, a schema version range and a transport guarantee.
3. At-least-once delivery and the consumer deduplication or compare-and-set are demonstrated.
4. Ordering assumptions and out-of-order handling are declared and tested where relevant.
5. Retry, timeout, breaker and `Unknown` handling are declared and tested at least in fixture form.
6. The end-to-end harness covers happy path, invalid signature, stale timestamp, replay, duplicate, out-of-order, timeout-retry and unsupported version.
7. The observability plan names the seam-level metrics.
8. Known gaps are listed as `Unknown` or `OD-*`, not as prose hedge.
