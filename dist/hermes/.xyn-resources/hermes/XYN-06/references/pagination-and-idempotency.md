# Pagination and idempotency

Use for list endpoints, cursors, stable ordering, retried mutations and duplicate-request handling.

## Deterministic pagination

A page is a contract, not a query. Decide:

| Decision | Required declaration |
|---|---|
| Style | Offset/limit or cursor; cursor is the default for growing collections |
| Page size | Default, maximum, and behavior above the maximum (`400` or clamp, stated) |
| Ordering | Total order including a unique tiebreak (for example `created_at desc, id desc`) |
| Cursor content | Opaque; encodes the last key or a versioned marker; not decodable by clients as business data |
| Cursor expiry | Lifetime and the response when expired (`400 invalid_cursor` or `410`, stated) |
| Mutation during paging | Behavior when an item is inserted, updated or deleted between pages (stable snapshot, keyset, or documented drift) |
| Empty page | `items: []` with `next_cursor: null`, same schema |
| Totals | Whether `total` is exact, approximate or omitted; approximate totals are not a contract surface |

Keyset / cursor works because it orders on the key, not the position. Offset breaks when items are inserted or deleted before the current offset: rows shift, get skipped, or repeat. If the project uses offset, the contract must say duplicates/skips are possible, and the cap must be bounded.

Minimal cursor contract:

```yaml
/invoices:
  get:
    operationId: listInvoices
    parameters:
      - in: query
        name: cursor
        schema: { type: string, maxLength: 512 }
      - in: query
        name: limit
        schema: { type: integer, minimum: 1, maximum: 100, default: 20 }
    responses:
      '200':
        content:
          application/json:
            schema: { $ref: '#/components/schemas/InvoicePage' }
      '400':
        description: Invalid cursor or limit
        content:
          application/json:
            schema: { $ref: '#/components/schemas/Error' }
```

Invariants to prove:

1. Paging through an unchanged collection yields every item exactly once.
2. Inserting an item before the current cursor does not duplicate or skip previously returned items.
3. Two identical requests return identical pages.
4. The maximum page size is enforced, not just documented.

## Idempotency keys for mutating operations

Any `POST`/`PATCH` the client may retry (payments, orders, sends, state changes) needs an idempotency contract. `PUT` and `DELETE` are idempotent by method semantics for the addressed resource; `POST` is not.

Declare:

| Element | Contract |
|---|---|
| Header | `Idempotency-Key`, a client-generated high-entropy string |
| Scope | Authenticated caller + operation (not global); a key cannot be reused across callers |
| Lifetime | How long the key and response are retained (for example 24h) |
| Payload binding | Store a fingerprint (hash) of the request body; same key with a different body is a conflict |
| Replay | Same key + same fingerprint returns the original status and body, including the original success result |
| Concurrency | A second in-flight request with the same key is either `409 in_progress` or waits for the first result |
| Failure | Only stored after the effect commitment; failures that may have side effects still store a record |
| Storage | Persisted with the result atomically with the side effect (Kanade/Tamaki own this) |

```yaml
/orders:
  post:
    operationId: createOrder
    x-requires-idempotency: true
    parameters:
      - in: header
        name: Idempotency-Key
        required: true
        schema: { type: string, minLength: 16, maxLength: 255 }
    responses:
      '201':
        description: Order created, or the original result on replay
        content:
          application/json:
            schema: { $ref: '#/components/schemas/Order' }
      '409':
        description: Key reused with a different payload, or in progress
        content:
          application/json:
            schema: { $ref: '#/components/schemas/Error' }
```

The optional vendor extension `x-requires-idempotency: true` lets `tools/openapi_lint.py` flag a mutating operation that omits the header parameter. It is an XYN convention, not an OpenAPI standard; document it in the spec description.

## Client-side retry contract

- Retry only on `429`, `503`, connection reset and timeouts, within a bounded attempt and time budget.
- Reuse the same idempotency key on retry; generate a new key only for a genuinely new intent.
- Do not retry `400`, `401`, `403`, `404`, `409` (except `409 in_progress` per the declared rule) or `422` blindly.
- Honor `Retry-After` when present.

## Evidence

| Case | Test |
|---|---|
| Page walk | Iterate a fixture collection; assert exact set and order |
| Insert during paging | Insert before/after cursor; assert no duplicate or skip |
| Cursor expiry | Expired cursor yields the declared error |
| Size cap | `limit` above max is rejected or clamped as declared |
| Replay | Send, drop the response, resend same key; assert original result |
| Payload mismatch | Same key, different body; assert `409` and no second effect |
| Concurrent duplicate | Two in-flight requests; assert exactly one effect |
| Key reuse by another caller | Assert isolation |

Idempotency guarantees must be proven with storage-level evidence (a unique constraint or atomic replay record), not by an in-memory dictionary. If the test ran on a fixture without the production store, record that difference.