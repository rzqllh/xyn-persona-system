# Error contract and validation

Use when defining status codes, error bodies, validation failures or the shape of client-visible errors.

## One error shape for every operation

Every operation, including success-only ones, declares at least one `4xx` and a shared error schema. The shared shape carries:

| Field | Purpose | Stability |
|---|---|---|
| `code` | Machine branch for the client (`invoice_not_found`) | Stable; never changes text meaning |
| `message` | Human, safe, actionable | May change wording; never used for branching |
| `field` / `errors[]` | Field path and reason for validation failures | Stable path format |
| `correlation_id` | Trace ID to give support | Always present |
| `retryable` | Whether the same request may be retried safely | Must match HTTP semantics |

Do not ship per-operation bespoke error bodies. A new code is added to the shared enum; a new shape is a new contract decision.

```yaml
components:
  schemas:
    Error:
      type: object
      required: [code, message, correlation_id]
      properties:
        code:
          type: string
          description: Stable machine branch. Clients branch on this, never on message.
        message:
          type: string
          maxLength: 500
        field:
          type: string
          nullable: true
        correlation_id:
          type: string
        retryable:
          type: boolean
```

## Status code selection

| Situation | Status | Body |
|---|---|---|
| Malformed syntax, unknown field, wrong type | `400` | `Error` with field path |
| Missing or invalid credentials | `401` | `Error`; do not reveal whether the object exists |
| Authenticated but not allowed | `403` | `Error`; same shape for all authorization failures |
| Valid request for an object the caller cannot see | `404` | Same body as a true missing object |
| Conflict with current state (version, duplicate, illegal transition) | `409` | `Error` with current state where safe |
| State validation failure independent of syntax (business rule) | `422` | `Error` — only if the project distinguishes `400`/`422` |
| Rate or quota exceeded | `429` | `Error` + `Retry-After` |
| Unhandled server defect | `5xx` | Generic `Error`; full detail in logs only |

Rules that protect the contract:

- `4xx` is for caller responsibility; `5xx` is for server responsibility. A dependency timeout that the client can retry is `503` with `Retry-After`, not `500`.
- Using `404` for "forbidden" where object existence is sensitive is a deliberate choice and must be consistent across the operation set, or it becomes an enumeration oracle.
- `409` carries the conflict reason and, when safe, the current resource version so the client can re-read and retry.
- `429` never reveals which counter, tenant or abuse rule fired; use a conservative `Retry-After` when several limits may apply.

## Validation rules at the boundary

Validate at the trust boundary and again where invariants live; client validation is not enforcement.

| Input | Required validation |
|---|---|
| Body | Type, required/optional, length, format, range, unknown-field policy |
| Path/query params | Type, enum, bounds; unknown query is either ignored or rejected per a stated policy |
| Headers | Auth presence/format, idempotency key format, content type |
| Ids | Format and well-formedness; then authorization (never the other way around) |
| Free text | Maximum length, control-char policy, encoding |
| Serialized numbers | Integer vs float, precision, scale; no float for money |
| Dates | RFC 3339 with zone; reject naive timestamps if the contract requires zone |

Unknown-field policy is a contract choice, not a default: strict (reject `400`) or lenient (ignore). Pick one per API family and describe it. Strict is better for mutation endpoints; lenient is friendlier for additivity but can hide typos.

## Error messages must be safe

Error bodies never contain stack traces, SQL, internal hostnames, raw account existence facts or secrets. Diagnostics go to logs with the `correlation_id`. The `message` is safe to show to an end user; when the client needs more, expose additional fields deliberately (for example `retryable`, `field`, `current_state`).

## Errors as a tested schema

- Every `4xx`/`5xx` example validates against the shared error schema in contract tests.
- Every documented `code` is exercised by at least one test.
- Adding a `code` is additive; removing or renaming one is breaking.
- The success response schema and the error schema are both versioned parts of the contract.

## OpenAPI encoding for errors

- Reference exactly one error schema from a component; do not inline a duplicate.
- List `4xx` (or specific `400`, `401`, `403`, `404`, `409`, `422`, `429`) and `5xx` for every operation, or a `default` response with the error schema.
- Set `operationId`, so error contracts can be cited per operation in tests.
- Declare `nullable: true` only together with a `type` (`nullable` without `type` is an ambiguous schema and a real defect).

`tools/openapi_lint.py` enforces the structural side of these rules (shared error schema, presence of a `4xx`/`default`, `nullable` without `type`). It cannot judge whether a status code was chosen correctly; that stays a review decision.