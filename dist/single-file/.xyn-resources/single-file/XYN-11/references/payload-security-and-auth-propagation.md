# Payload security and auth propagation

Authenticating a producer is not authorising a downstream action. The seam between systems is exactly where identity, signature and authorisation get confused: a valid signature on an inbound webhook does not mean the receiver may do anything; a valid bearer token to an outbound call does not mean the downstream should receive the original user's privileges unchanged. This reference fixes the rules per trust boundary. Threat-driven verification of the controls themselves remains Sae's; this kit owns the integration contract.

## Inbound webhook: signature and replay

A webhook arrives over a public path from a remote sender. Treat the whole inbound request as untrusted until it passes both checks below.

| Check | Requirement | Failure handling |
|---|---|---|
| Signature correctness | HMAC over the *exact raw body bytes as received*, before parsing, decoding or transforming | Reject `401`; do not log the raw body beyond a redacted excerpt |
| Algorithm and key | From trusted endpoint configuration; rotate with an overlap window | Unknown key id -> reject; do not fall back to a default |
| Timestamp freshness | The timestamp header is signed alongside the body; reject if `now - timestamp > tolerance` or `timestamp - now > tolerance` | Reject `401` with a stable error; do not ack |
| Replay | Event id seen store or timestamp window stops a captured valid request from being reused after the fact | Reject `401` or return stored result if only duplicate; see below |
| Event identity | A stable event id is present and validated | Reject `422` if missing |
| Schema | Body validates against the declared schema version | Reject `422` for unknown event types/versions; `400` for shape violations |

Signature rules:
- Use HMAC-SHA256 (or the vendor's stronger scheme). Never design a custom cryptographic scheme.
- Compare in **constant time**.
- Sign the timestamp header together with body: `hmac(secret, f"{ts}.{raw_body}")`. If the timestamp is outside the signed message, an attacker can change it freely.
- Never parse first and re-serialise before signature check. Re-serialising changes the bytes and breaks the signature or, worse, allows a parser-differential attack.
- Ack only after durable acceptance or deliberate rejection. A `5xx` or no response means the sender will retry (correct when you could not durably accept).
- Permitted status semantics: `2xx` = durably accepted (or deliberately rejected by a stable business rule, if the sender documents that); `4xx` for a sender error that retrying will not fix and the operator must investigate; `5xx` for "try again later".

### Replay protection vs duplicate delivery

Two different concerns land on the same endpoint:

- **Replay protection** (security): a captured valid webhook should not be usable later. Freshness + event-id replay store achieves it.
- **Idempotent duplicate delivery** (correctness): the same event sent by the sender on legitimate retry is safe. See [idempotency-ordering-and-replay.md](idempotency-ordering-and-replay.md).

When in doubt, answer the duplicate with the same stored result rather than a rejection — unless the freshness window was violated, in which case reject.

## Identity propagation across systems

When service A authenticates user U, the call to service B has to carry *some* statement of the user's identity or the delegated authority for the operation. There are three patterns, each with a clear contract:

| Pattern | Carries | Consumer trusts | Risk |
|---|---|---|---|
| Token relay (forward bearer / mTLS cert) | The original token | The downstream re-validates it | Token audience scope may be too broad; leaked token usable at every downstream |
| Token exchange (RFC 8693 / OAuth 2.0) | A new token minted for the downstream, with narrowed audience and scope | The downstream's own issuer / trust | Complexity; misconfigured exchange over-scopes |
| Internal identity assertion (signed JWT with `sub`, `scope`, `audience`) | A statement about who the original caller was for this operation | The downstream verifies signature and audience | Long-lived keys, no revocation story |

Rules per seam:

1. **Declare which pattern** is used for each trusted-to-trusted call.
2. **Audience is checked downstream.** A token minted for service A is not accepted by service B.
3. **Scope is narrowed, never widened.** The downstream gets the subset of capabilities it needs for this call, not the caller's entire set.
4. **Internal service identity proves the callee is internal; it does not prove the user.** Both must be present if the operation is on behalf of a user.
5. **Tenant / project / subject is derived from the authenticated identity, not from a request body field.** If a tenant id is accepted in the body, it is validated against the caller's scope.
6. **Never forward the user's credentials (password, refresh token, session cookie) to a downstream service.** If a downstream needs user-context credentials, it uses its own delegated flow.

### Outbound calls to a partner or external API

- Use a per-tenant or per-integration credential scoped to the seam. Never share a single global secret across subscribers.
- Store secrets in the project's secret store (Ritsuko owns deployment), not in the repo, not in tests, not in logs.
- Rotate on a calendar; rotation must be possible without downtime (two valid keys during overlap).
- Log the *seam id*, the outgoing *request id*, and the *identity class*, not the secret or the full URL when it can carry a token.

## Logging and observability at the boundary

The integration adapter's logs are the seam's record. They must let a reviewer reconstruct "what happened" from the producer side and the consumer side.

| Field | Required | Notes |
|---|---|---|
| seam id | yes | Matches the seam inventory |
| correlation id / trace id | yes | Propagate from caller when present |
| causation id (event / message id) | for events | Allows replay reasoning |
| identity class | yes | e.g. `partner:billing`, `user:U-123`, `tool:mcp-invoice` — never a secret |
| contract version | yes | Producer and consumer wire version |
| outcome category | yes | `ok | rejected:<code> | transient:<class> | unknown` |
| attempt number | for retries | |
| body excerpt | only with sensitive-data redaction | never full tokens, secrets, PII |

Test that secrets never appear in logs; a refactor to a broader logger can leak them.

## Outbound URL handling (SSRF)

Any field that causes the server to fetch a URL — a webhook target, image import, callback URL — is an SSRF boundary. The integration contract must declare the allowed scheme (for example `https` only), the allowed host categories, and that private, loopback and link-local addresses are refused. The schema should not promise arbitrary URL fetching the server will refuse.

## Handoff

Threat model and control selection: Sae. Signing secret storage and rotation: Ritsuko. Token validation library and realm: Kotone (contract) / Kanade (implementation). Reliability of retry on non-ack: Kanade/Ritsuko. Independent verification of signature and replay: Rinne.