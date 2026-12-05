# Retry, circuit breakers and partial failure

The most common seam disagreement is who retries after a timeout. Both sides retrying the same write multiply effects. Neither side retrying loses the work. This reference fixes, per seam, who owns each failure and what "unknown" means.

## Timeouts, retries and backoff — declared per seam

A timeout is not failure. It is an *unknown outcome*: the remote may not have received the request, may be processing it, or may have committed and lost the response. The handler's next action depends on which of those is plausible.

| Failure | Retry allowed? | When | Effect on side effects |
|---|---|---|---|
| Connection refused before send | Yes, transient | Bounded exponential backoff with jitter | No effect was possible; safe |
| DNS error | Usually yes, then alert | After retries exhaust, escalate | Same |
| Read timeout after request sent | Only with idempotency / reconciliation | If the operation is idempotent by key, or the consumer can reconcile | May have committed; the timer says nothing |
| Write timeout before flush | Treat as connection failure | Safe | None |
| `429 Too Many Requests` | Yes | Honour `Retry-After`, then backoff | None |
| `5xx` from a known transient class | Yes, bounded | Backoff; circuit breaker if sustained | May have committed if the 5xx is post-commit |
| `4xx` validation, auth, conflict | No | Surface to the caller | None; treat as rejected |
| Idempotency conflict (`409 in_progress` / different payload) | Per contract | Wait for original result, or reject | None; never re-apply |

### Retry ownership

- **The producer owns retries for its outbound calls.** One owner per seam. If both producer and consumer retry, duplicate effects.
- **The bus/receiver owns redelivery for inbound webhooks and at-least-once consumers.** The consumer acks only after its durable effect; the transport retries on non-ack.
- **No silent retries across a `4xx`.** Those are contract violations, not transient.
- **Retry budget.** Bound by count, by total elapsed time, and by overall deadline. A retry that exceeds the caller's deadline is wasted work.
- **Jitter.** Always, to break thundering herds; full jitter for timeouts is the simplest defensible choice.

## Backoff shape

```text
attempt | base delay = min(cap, base * 2^(attempt-1)) | jitter: random in [0, delay]
1       | 100 ms | ...
2       | 200 ms | ...
3       | 400 ms | ...
4       | 800 ms | ...
budget  | max_attempts = 5, deadline = caller deadline - safety margin
```

The specific numbers are project-specific. The requirement is that they are declared, bounded by a deadline, and tested with an injected clock. Untested retry loops drift into runaway amplification under load.

## Circuit breakers

A circuit breaker stops hammering a remote that is failing, so that recovery is possible and the producer fails fast.

| State | Behaviour |
|---|---|
| Closed | Calls pass. Track failure rate or consecutive failures |
| Open | Calls fail immediately with a declared local error. Retry only after the cooldown |
| Half-open | A limited number of probe calls; if the probe succeeds, return to Closed; if it fails, return to Open with a longer cooldown |

Choose what counts as a failure: connection errors and timeouts usually count; `4xx` responses usually do not (the remote is healthy). Distinguish "unavailable" (breaker opens) from "the caller sent rubbish" (no breaker impact).

Contract the breaker's behaviour with the consumer:
- What response does the caller see when the breaker is open?
- Is the open state visible in metrics, dashboards and logs by seam id?
- When the breaker half-opens and probe fails, does the caller retry (yes, per the declared retry owner) or surface immediately (per contract)?

## Partial failure

When both sides commit independently, there is almost always a window where one committed and the other did not. The integration must say what exists in that window.

| Step | What may be true | Consumer action |
|---|---|---|
| Producer committed, then timed out on the ack | Producer has the fact; consumer may not | Producer's retry (with same idempotency key) delivers; consumer applies once |
| Producer published, consumer crashed mid-apply | Event exists; consumer partial | Consumer must roll back its partial or be idempotent to resume; relay redelivers |
| Outbox written, relay not yet published | Producer has fact; bus does not | Relay eventually publishes; consumer may see it late |
| Relay published, consumer permanently rejects | Producer and bus have fact; consumer will not | Dead-letter queue + alert + operator decision (skip, compensate, fix) |
| Producer and consumer both committed, then bus replays | Both have fact; bus redelivers | Dedupe in the consumer |
| Producer rolled back but published anyway | Bus has phantom event | Outbox prevents this; if it happens, consumer must reject/ignore by event id |

### Reconciliation

When `Unknown` outcomes are possible, an operator or scheduled reconciliation must be able to compare producer and consumer state by a stable key. Reconciliation:

1. Is scoped by seam, time window and key (for example invoice id).
2. Reads the producer's authoritative state and the consumer's applied state.
3. Calls the integration operation idempotently to close the gap, or records a compensating action.
4. Is itself idempotent and safe to run repeatedly.

A reconciliation job is also the only correct way to clean up after a lost `Unknown`; "just retry until it works" is not.

## What not to do

- A retry that generates a new idempotency key or event id every attempt; that is a new work unit, and side effects multiply.
- A broad `try/except` that converts every exception to a retry; that retries logical errors forever.
- A circuit breaker whose cooldown is too short to recover; the breaker becomes a self-DoS.
- A consumer that acks before its effect; the message is gone, the effect lost, and the operator has no signal.

## Handoff

Retry budgets and deadline propagation: Kotone (client-facing) and Kanade (server-side). Breaker observability and alerting: Ritsuko. `Unknown` reconciliation storage: Tamaki. Independent verification: Rinne.