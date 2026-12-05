# Auth, tenancy and abuse

Use when an operation crosses an identity, tenant, quota or webhook trust boundary. Implementation and threat review remain Sae's; Kotone owns the contract these controls must satisfy.

## Authorization at resource and tenant scope

Authentication answers "who is calling"; authorization answers "may this caller do this to this object in this tenant". Method-level role checks are not enough.

Checklist per operation:

| Check | Failure to reject |
|---|---|
| Caller scope includes the operation | Public endpoint accidentally requires admin |
| Object belongs to caller's tenant/org | Cross-tenant object id returns data |
| Caller has the object-level relation (owner, member, delegated) | Caller reads another user's invoice in the same tenant |
| Write checks the same scope as read | Read is scoped, write is not |
| Deletion and state transitions check the current state and scope | Bypassing workflow via a direct state endpoint |
| Bulk, export, search and file endpoints scoped per object | List/export leaking across scope |
| Error and timing do not distinguish existence | `403` for existing foreign object vs `404` for missing |

Foreign-object existence: return `404` with the same body as a genuine miss when existence is sensitive, or `403` with the same timing and shape for all authorization failures. Pick one policy per API and state it. Mixed policies are an enumeration oracle.

## Tenancy in the contract, not only in code

- Tenant identity is derived from the authenticated principal, not from an attacker-controlled body/query field. If a tenant id is accepted, it must be validated against the caller's scope.
- Pagination, idempotency keys and cursors are scoped to the caller and tenant, revealing nothing about other tenants.
- Cache keys and derived objects are tenant-scoped (Kanade owns implementation).
- Codes across tenants return the same error shape; no "tenant not found" vs "forbidden" leak.

## Rate limits, quotas and abuse

The contract declares, per operation or operation family:

| Element | Declaration |
|---|---|
| Scope of limit | Per caller, tenant, IP, target identity, or combination |
| Sustained allowance | Requests per window |
| Burst | Short-term excess that legitimate clients need |
| Concurrency | Maximum in-flight if relevant |
| Cost weighting | Expensive operations weighted, not counted equally |
| Rejection | `429` with the shared `Error` schema and `Retry-After` |
| Counter-store failure | Fail open, degraded allowance or closed; documented impact |
| Exemptions | Trusted jobs, support tools — named, not "internal" |

An IP-only request count is rarely sufficient for authenticated or distributed abuse. Password reset, login, OTP and invite endpoints are limited by source and by target, with equivalent external behavior whether or not the target exists, so the limiter is not an enumeration oracle. See `upstream/skills/superior-api-security/references/rate-limiting-and-abuse-controls.md` for the full method.

## Webhook security contract

A webhook is an inbound request from a remote system across a trust boundary.

| Requirement | Contract |
|---|---|
| Signature | Over the exact raw body as received, before parsing or transforming |
| Algorithm and key source | From trusted endpoint configuration; not from a body field without an allowlist |
| Timestamp | Enforce a maximum age; reject stale and future-dated beyond the window |
| Replay | Retain enough event identity to reject a genuine replay inside the window |
| Rotation | Overlap window with both keys valid; retire after the overlap |
| Acknowledgement | `2xx` only after durable acceptance or deliberate rejection; otherwise fail so the sender retries |
| Dedupe | Process duplicate deliveries idempotently by event id |
| Authorization | Signature valid is not permission to mutate any resource; apply resource and tenant checks |
| Retry | Documented retry schedule and the declared terminal failure behavior |
| Secrets | Per-subscriber signing secret, revocable; subscription revocation invalidates future deliveries |

Webhook event payloads themselves are a versioned contract: event id, type, version and a stable body shape. A schema change to an event follows the same compatibility classes as the API.

## Outbound calls and SSRF

Any field that causes the server to fetch a URL (image import, webhook target, callback) is an SSRF boundary. The contract states the allowed scheme, allowed host categories and the fact that private/link-local addresses are refused. The schema should not promise arbitrary URL fetching if the server will refuse most URLs.

## Evidence

| Case | Test |
|---|---|
| Cross-tenant object by id | `404`/uniform error, no data |
| Role escalation | `403`, same shape as other authorization failures |
| Missing/expired token | `401`, no object data |
| Rate boundary | First rejected request appears at the documented threshold |
| `429` body | Validates against the shared error schema; `Retry-After` present |
| Webhook tampered body | Signature fails |
| Webhook stale timestamp | Rejected |
| Webhook replay | Deduped or rejected per policy |
| Webhook wrong signing key | Rejected |

Run these as negative contract or integration tests. A token-helper unit test does not prove the endpoint uses it. Treat Sae's review as the authority on whether the controls are sufficient.