# Webhook receiver harness

`webhook_receiver_harness.py` is an original XYN, standard-library-only, fully offline simulation of one integration seam: a remote producer sending a signed `invoice.paid` webhook, and a local idempotent consumer applying it. It runs in a single process with no sockets, no subprocesses, no threads, no external service and no wall clock in the logic (`now` is injected).

It exists to make four seam properties **observable** without standing up a network:

1. HMAC-SHA256 signature over the exact raw body, with a symmetric timestamp tolerance.
2. Idempotent delivery: duplicates in any signed form apply exactly one effect; contradictory re-payment is surfaced, never written twice.
3. Out-of-order delivery: gaps are held and re-delivered in order; older events cannot regress state.
4. Timeout-then-retry: the retry is recognised as the same work unit.

## Run

From this directory:

```
$env:PYTHONDONTWRITEBYTECODE=1
py -3.13 webhook_receiver_harness.py
```

Exit code `0` when every scenario is PASS, `1` otherwise. Output is a fixed `RESULT / CASE / DETAIL` table followed by `SUMMARY: <n>/<total> PASS`.

Unit tests (also from here; either of these invocations works because `test_harness.py` puts its own directory on `sys.path`):

```
$env:PYTHONDONTWRITEBYTECODE=1
py -3.13 -m unittest discover -s tools -v
py -3.13 -m unittest discover -s . -v
```

## Scenarios and the invariant each proves

| Case | Invariant |
|---|---|
| valid signature accepted | Correct HMAC over the raw body applies one effect |
| wrong signature rejected, no effect | Bad signature returns `401 invalid_signature` and records nothing |
| stale timestamp rejected (tolerance 300s) | Request older than tolerance by 1s returns `401 timestamp_expired` |
| skewed-future timestamp rejected | Symmetric check: `401 timestamp_in_future` |
| timestamp exactly at tolerance accepted | Boundary is inclusive, not off-by-one |
| tampered body breaks signature | Changing `amount_minor` after signing yields `401 invalid_signature` |
| duplicate delivery yields one effect | Same event id and payload delivered twice → `ok` then `duplicate`, `effects == 1` |
| contradictory re-payment surfaced, one effect | Bookkeeping lags the effect after a crash; a different event with the same `seq` returns `conflict` and is recorded in `Store.conflicts`; still `effects == 1` |
| older event after a crash does not regress | Bookkeeping lost to a crash; a late older event returns `stale_ignored`; `paid_seq` does not move back; no conflict recorded |
| out-of-order gap held, then applied in order | A `seq` that skips its predecessor returns `409 out_of_order_gap` and is not recorded; predecessor applies; the re-delivered `seq` returns `already_paid`; one effect |
| timeout+retry yields one side effect | Same event id and payload re-sent after a "lost" response → `duplicate`, one effect |
| unsupported version rejected | `version: 2` returns `422 unsupported_event` and records nothing |
| malformed body rejected | Non-JSON returns `400 malformed_body` even with a valid signature over the garbage |

## Why these design choices are in the tool

- **Timestamp is signed with the body** (`hmac(secret, "<ts>.<raw_body>")`) so it cannot be changed without invalidating the signature.
- **Signature check precedes parsing.** The tool verifies over raw bytes; it does not re-serialise the body it parsed. `serialize()` is used only on the producer side.
- **Constant-time comparison** via `hmac.compare_digest`.
- **An event is recorded only when applied.** A gap `409` is not "seen"; the in-order re-delivery is applied rather than lost as a duplicate. Identical payloads are duplicates via the stored raw bytes.
- **Two separate guards.** `applied_seq` is the ordering gate (gap/stale decisions); `paid_seq` is the durable compare-and-set. Only a `seq` strictly newer than the durable fact may write; an older one is `stale_ignored`; the same `seq` from a different event is `conflict`; a newer `seq` on the terminal paid state is `already_paid` (no-op).
- **A contradiction is surfaced, never swallowed.** It is recorded in `Store.conflicts` and returned as `conflict` — not a second write, and not a silent success.

## Limits — what this does not prove

- **In-process only.** The store is a Python `dict`. There is no real transport, webhook sender, queue, broker, database, lock or transaction. This is not a network test, a contract test against a partner, or an end-to-end test against the real service.
- **Not a concurrency test.** No threads or processes; it does not prove multi-consumer behaviour, broker partition assignment, `skip locked`, MVCC or serializable isolation.
- **Dedupe durability is not proven.** In production the event-id and effect record must be written in the same atomic transaction (Kanade/Tamaki). The harness demonstrates the algorithm, not the storage guarantee; it cannot detect a production store that lacks a uniqueness constraint.
- **No clock skew realism.** `now` and the timestamp header are integers supplied by the caller. Real skew, monotonic clocks and DST are not modelled.
- **Ordering policy is one of several.** The tool implements **hold-and-409** for a gap. A real seam might choose per-key buffering, an unbounded tombstone window, or a last-writer-wins policy; each is valid only when declared and tested on the target transport.
- **One event shape.** `invoice.paid@v1` only. It does not exercise other event types, batch/per-item partial success, or the outbound path (retries, circuit breaker, backoff). Those remain static/method evidence from the references unless the project's tests cover them.
- **Replay protection is in-memory.** `seen_events` lives for the receiver instance. Production needs a durable replay store with a retention policy; replay outside the harness lifetime is `NOT_TESTED`.
- **No auth propagation.** It checks the inbound signature only. Token relay, audience, scope and tenant derivation are not simulated.
- **No third-party verification.** The tests prove the tool behaves as documented. They are not independent QA of a production seam; that is Rinne's review of the project's evidence.

If the tool cannot run (wrong Python, missing file), report `TOOL_UNAVAILABLE`, never `PASS`. A 13/13 here means "this algorithm is correct in-process", not "the integration is verified".

## File map

- `webhook_receiver_harness.py` — receiver, store, scenarios, CLI.
- `test_harness.py` — `unittest` scenarios plus signature and idempotency edge cases and CLI exit-code assertions.

The tool, tests and this README are original XYN work. The methods they encode are informed by the pinned texts listed in [../PROVENANCE.md](../PROVENANCE.md); no upstream code is copied into the tool.