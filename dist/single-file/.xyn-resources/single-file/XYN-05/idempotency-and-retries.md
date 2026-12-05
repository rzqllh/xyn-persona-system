# Idempotency and retries

Source rules: [transactions and consistency](../upstream/skills/superior-database/references/transactions-and-consistency.md) (idempotency, retries), [upsert](../upstream/skills/supabase-postgres-best-practices/references/data-upsert.md), [resilience](../upstream/skills/superior-reliability/references/resilience-and-graceful-degradation.md) (retry selectively).

## Two retries that are not the same

| Retry | What repeats | Requirement |
|---|---|---|
| Transaction retry | One statement batch after a serialization failure or deadlock | The whole transaction body is safe to re-run |
| Operation replay | A whole request after an ambiguous response | A stable idempotency key plus a stored outcome |

A rolled-back database transaction does not undo an external effect that already happened (charge, email, message broker ack). Separate database retry from whole-operation retry and track the external effect with an idempotency key or an established workflow.

## Idempotency record contract

Scope the key by authenticated caller and operation, not the key alone. Store:

| Field | Why |
|---|---|
| `caller`, `operation`, `key` (composite primary key) | One caller cannot collide with another |
| Payload fingerprint (canonical JSON hash) | Detects reuse with a changed body |
| Outcome status code and response body | Replays return the original outcome, not a new execution |
| Created-at / expiry policy | Bounded retention |

Procedure:

1. Open the transaction.
2. Read the idempotency record. If present, compare fingerprint. Match: return stored outcome. Mismatch: reject with a conflict, change nothing.
3. If absent: run the state change and the side-effect record in the same transaction.
4. Write the idempotency record in the same transaction.
5. Commit.

Do not "check, then insert later in a new transaction". The gap still races. The whole check-and-write must share one atomic boundary; the [fixture](transactional-fixture/README.md) scenario `replay_and_reuse` proves this on the cancel and reuse paths.

## Retry budget and classification

- Retry only transient outcomes: deadlock, serialization failure, connection reset, upstream 429 with trustworthy guidance, timeouts before commit.
- Do not retry validation errors, authorization failures, unique-constraint conflicts that carry a business meaning, or a request whose idempotency key already produced a business rejection.
- One end-to-end deadline for the user; backoff-with-jitter between attempts; a hard attempt cap. Retry amplification across gateway and worker layers is a defect.
- Persist `attempts` and `last_error` on the retried unit, move to a terminal `failed` state at the cap, and make terminal jobs unclaimable. The `job_retry_budget` scenario demonstrates the transition.

## Anti-patterns

| Pattern | Why it fails |
|---|---|
| `select ...` then `insert` to dedupe | Race; two requests both see nothing |
| Idempotent read, non-idempotent write | Replay re-runs the side effect |
| Mutating on GET | Retries and prefetch double the change |
| Keyed by body hash only | Legitimate identical bodies from one caller collide or a key reuse with a different body silently passes |
| Idempotency record written after commit | Crash between commit and record leaves no replay path |

Hand-off: HTTP header/field for the key and error codes to Kotone; the persistence form and retention to Tamaki.