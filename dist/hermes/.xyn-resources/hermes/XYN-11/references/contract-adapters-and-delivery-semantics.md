# Contract adapters and delivery semantics

An adapter turns one system's contract into another's. It is the only place permitted to translate shape, naming and error categories. When an adapter changes meaning, drops a field, swallows an error or relabels a status, it has become a silent incompatibility. The rule is: translate explicitly, or refuse.

## Adapter anatomy

Every adapter has four stages. Keep them separable and each testable alone.

```text
inbound wire bytes
  -> authenticate and authorise (boundary)
  -> decode and validate against producer schema version
  -> map producer contract -> local canonical contract (pure function)
  -> invoke local domain operation
  -> map local outcome -> consumer contract (pure function)
  -> encode response or ack
```

1. **Authenticate/authorise** is per transport and per trust level. Never inside the mapper.
2. **Decode + validate** uses the producer's declared schema. An unrecognised schema version is rejected, not guessed.
3. **Map** is a pure function with explicit inputs and outputs, no I/O, no clock, no randomness. It is the one place where you can prove data translation with a table-driven test.
4. **Invoke** is the domain call. Its result is a discriminated union: `Ok(value)`, `Conflict`, `Rejected(reason)`, `Transient(failure)`, `Unknown(outcome_possible=true)`. The adapter does not collapse these.
5. **Map outcome back** preserves the distinction. `Rejected` becomes the consumer's actionable error; `Unknown` becomes "cannot confirm" not "failed" and not "succeeded".

## Contract pairs per transport

| Seam | Contract kind | What the adapter must declare |
|---|---|---|
| HTTP / REST | OpenAPI (requested to Kotone) | method, path template, status codes and their categories, content type, auth header/query, error schema, idempotency header, pagination style |
| RPC / gRPC | `.proto` package + service version | message field presence, optional fields, enum unknown handling, deadline propagation, error detail codes |
| Message / event | event catalog entry with `type` + `version` | producer group, partition key, ordering key, headers (trace, causation, correlation), delivery guarantee, schema version |
| Webhook inbound | event catalog entry + sender's signing spec | signature header, timestamp header, secret, event id, retry schedule, dedupe horizon |
| Plugin / in-process extension | host API version + capability set | what the plugin may call, what it receives, sandbox/runtime limits, isolation boundary |
| MCP tool | tool input/output schema + declared capabilities | tool name, version negotiation, resource and prompt capabilities advertised, which outputs are untrusted text |
| Shared store / table | table contract (requested to Tamaki) | columns, nullability, constraints, owner, who may write |

If a contract source does not exist, name it "implicit" in the seam record and write the minimum schema the adapter actually assumes. An implicit contract is not evidence that both sides agree.

## Delivery guarantees, honestly named

The transport determines the achievable guarantee. Do not claim a stronger one than the system happens to provide.

| Transport | Typical guarantee | What it does not give you |
|---|---|---|
| HTTP request/response | at-most-once from the client's view unless idempotent | retries can create duplicates on the server |
| HTTP webhook from a partner | at-least-once (retried on non-2xx) | ordering; one event can arrive several times; sender may stop retrying |
| At-least-once broker (Kafka, SQS, RabbitMQ, most managed queues) | at-least-once | no duplicates, no ordering on every topic, no exactly-once side effects |
| At-most-once broker (best-effort publish) | at-most-once | durability |
| Kafka with idempotent producer + transactions | exactly-once within the Kafka transaction, between Kafka and possibly a downstream consumer using read-committed | atomicity against side effects outside the transaction |
| Outbox + relay | at-least-once from the bus to consumers | global ordering, exactly-once; the relay itself can redeliver |
| In-memory/local function | whatever the caller does | durability across a crash |

**Rule.** "Exactly-once" is only legitimate when the effect being counted is inside the same atomic scope as the dedupe record. Across independent systems, the contract is *at-least-once delivery plus atomic deduplication in the consumer* (an idempotent state transition). State it that way in the seam record, then show the test that proves one effect across duplicates.

## Adapter rules

- **Translate every field explicitly.** Field-by-field mapping with tests. Implicit "pass the whole object through" mappers inherit every future producer change without review.
- **Unknown fields.** Decide per field: ignore (with a recorded decision), reject, or carry through. Do not silently drop a field that is part of the meaning.
- **Unknown enum values.** Consumers must have an `unknown` fallback. Producers may add values only if consumers are proven tolerant (see [compatibility-and-versioning](compatibility-and-versioning.md) in Kotone's kit).
- **Units and types.** Money in integer minor units with currency, never floats. Durations in milliseconds with an explicit field name, not "expires". Timestamps as RFC 3339 with offset; see [data-mapping-and-canonical-terms.md](data-mapping-and-canonical-terms.md).
- **Errors.** Translate provider-specific codes into a *closed* local taxonomy. Preserve the original cause internally (structured log field), expose a safe message outward. Never map an unknown provider error into "success" or "retryable" without evidence.
- **Never throw-away.** A provider that returns partial success (HTTP 207, batch results with per-item errors, multi-status event) must surface per-item outcomes. "Overall 2xx" is not "all items succeeded".
- **Compatibility declaration.** The adapter's README or docstring states the producer version range it accepts and the consumer version range it emits, so change review has something to diff.

## Worked adapter contract (invoice-paid webhook example)

```text
seam:   S-01 inbound invoice-paid webhook
in:     POST /hooks/partner, content-type application/json, HMAC + timestamp headers
schema: invoice-paid@v1 { event_id, type, version, occurred_at(RFC3339), invoice{id, amount_minor, currency}, schema_version }
out:    local domain operation InvoiceMarksPaid(invoice_ref, amount_minor, currency) -> Ok | Conflict(already_paid) | Unknown
error:  unknown event type or schema_version -> 422 rejected(unsupported_event), never 200
dedupe: event_id, retained in storage with the paid transition atomically
idem:   InvoiceMarksPaid is a compare-and-set on invoice state; already_paid returns Conflict with original result
```

This shape is the one the local tool `tools/webhook_receiver_harness.py` exercises in-process. See [tools/README.md](../tools/README.md) for exactly which behaviours it proves and which it does not.

## Anti-patterns that look like integration

- An adapter that "fixes" the payload silently and never reports the original.
- A mapper that maps all provider errors to `500` and relies on the caller to retry.
- A consumer that acks a message before its durable effect.
- A callback handler that returns `200 OK` to stop retries, then schedules work in memory that can be lost.
- A generic `pass-through` JSON blob treated as the contract.

## Handoff

Contract shape and status codes: Kotone. Domain atomicity and idempotency record: Kanade. Persistent dedupe store: Tamaki. Signing and abuse: Sae. Independent proof: Rinne.