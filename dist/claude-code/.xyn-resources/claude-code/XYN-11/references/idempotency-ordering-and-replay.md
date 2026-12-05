# Idempotency, ordering and replay

At-least-once transports deliver duplicates; distributed clocks and concurrent consumers reorder messages; operators replay history after an outage. The consumer, not the producer, owns the guarantee. This reference is about designing the consumer so duplicates, reordering and replays produce the same observable state as a single in-order delivery.

## The consumer idempotency contract

For each inbound message, command, webhook or tool invocation, declare:

| Element | What to write |
|---|---|
| Identity key | The value that identifies "the same unit of work" across deliveries. Use the producer's event id when it is stable; otherwise a natural key (for example `invoice_id` + state transition). Do not use the delivery id or message offset — retries change those |
| Scope | The project/store scope within which the key is unique |
| Dedupe store | Where "already applied" is recorded: same transaction as the effect, or a conditional write on the effect itself |
| Retention | How long the dedupe record lives. Must be at least the producer's maximum retry window plus operator replay window |
| Effect | The durable write(s) that the duplicate must not repeat |
| Result on duplicate | Return the stored result if the original was success; a stable conflict if the original was a rejection; never a second effect |

### The two legitimate implementations

1. **Record-with-effect (preferred).** Store the dedupe record and the effect in the same atomic transaction. On duplicate, the record exists and the handler returns the stored result. This is what an idempotent consumer is when the store supports transactions.
2. **Compare-and-set on the effect.** Make the effect itself conditional on the current state (for example `UPDATE invoice SET status='paid' WHERE id = ? AND status <> 'paid'`). The "already applied" case is a zero-row update that the handler recognises as a duplicate. This works when the effect is naturally idempotent in shape.

Do not claim idempotency with only an in-memory `set` of seen ids. That set is lost on restart, not shared across instances, and unbounded in growth. It proves the algorithm in a single process; it does not prove the integration. The local harness demonstrates the algorithm; the production store is Tamaki's.

## Duplicate delivery: at-least-once vs exactly-once

The observable end state of an idempotent consumer after K duplicate deliveries is the same as after one delivery:

```text
delivery 1: event_id=E1, handler applies effect -> state = paid, dedupe[E1] = ok
delivery 2: event_id=E1, handler sees dedupe[E1], returns ok, no new effect
delivery 3: event_id=E1, same
```

This is the at-least-once delivery contract combined with an atomic deduplication. It is what most integration teams actually mean by "exactly-once"; the only difference is the vocabulary in the seam record, and the honesty of saying "exactly one effect" rather than "exactly one delivery".

## Ordering

Ordering is always relative to some key. There is no global order across independent systems.

| Ordering model | Guaranteed | Consumer design |
|---|---|---|
| None | Anything at anytime | Every message must be independently meaningful; carry version or occurrence time if order matters |
| Per key (partition key, stream key) | Order within one key | Pick a key whose semantics match the work: `invoice_id`, not `tenant_id`, not `region` |
| Total order | Single stream | Costly to scale; usually must be partitioned anyway |

### Handling out-of-order delivery

The consumer has to detect and handle delivery that violates the assumed order.

1. **Carry a sequence or version.** Per-key monotonically increasing `version` or `seq`, written by the producer under its own serialization. Do not use wall-clock timestamps as sequence; clocks disagree.
2. **Detect regression.** A lower `version` than the last applied for the key is out of order.
3. **Decide per-effect.** An out-of-order message that is **older** than the applied state can be dropped (state already reflects a newer fact). An **unexpected newer** message skipped a predecessor: either it is applied if it is order-independent, buffered until the gap fills, or rejected with a per-key `taken_over` decision. Never "apply anyway" without recording the choice.
4. **Do not block the whole consumer on one gap.** A missing predecessor for key A must not stall consumers on key B.

### Handling replay

Replay is the deliberate redelivery of earlier messages after an outage, incident response or reprocessing. Replays are not the same as out-of-order delivery: they may arrive in a *different partition* and after unrelated newer state.

- Replay **must be safe by construction**, not by memory: dedupe or compare-and-set handles it.
- A replay of an already-applied event is a duplicate and returns the stored result.
- A replay of a not-yet-applied event is applied under the same rules as any other delivery.
- Recording "from offset X to offset Y on date Z" in the seam record is mandatory, so Rinne can reproduce it.

## Replay protection vs replay recovery

These are different words that sound the same.

- **Replay protection** is a security property: a remote caller cannot take a captured signed webhook and replay it later to repeat the effect. It uses a timestamp window and an event-id seen store; see [payload-security-and-auth-propagation.md](payload-security-and-auth-propagation.md).
- **Replay recovery** is a correctness property: an operator can re-run past messages and the consumer remains correct. It uses dedupe and compare-and-set.

Both must be present and tested separately.

## What the harness proves and does not

`tools/webhook_receiver_harness.py` proves, in a single process: duplicate delivery yields one effect; out-of-order delivery handles a version regression; a timeout-then-retry yields one side effect. It does not prove: storage-level reliability, multi-process concurrency, broker partition assignment, clock skew across hosts, or that the production dedupe store has a uniqueness constraint. Those are Tamaki's store contract and Rinne's independent verification.

## Handoff

Effect atomicity and outbox/queue mechanics: Kanade. Dedupe schema, retention and unique constraint: Tamaki. Replay-procedure and outage recovery: Ritsuko. Independent proof of duplicate and out-of-order cases: Rinne.