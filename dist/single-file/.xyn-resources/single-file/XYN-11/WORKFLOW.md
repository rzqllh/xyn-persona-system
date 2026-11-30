# Integration adapters and interoperability

## Define the boundary

List producer, consumer, host versions, supported transports, data schemas, authentication model, authorized effects, and degraded behavior. Write a mapping from upstream result to local result, including absence, timeout, permission denied and unrecognized version. Set absolute resource and time bounds before connecting. Prefer a narrow local protocol and a test double. Introduce a third-party SDK only when the chosen runtime path needs it and explicitly declare its version and constraints.

## Implement transport and capability negotiation

1. Keep wire parsing and authentication at the boundary. Normalize provider-specific errors into distinct, stable categories. Pass only required claims and data to the domain. Preserve trace identifiers but redact credentials and user payloads from diagnostics.
2. For MCP, initialize and negotiate protocol version and advertised capabilities before calls. Model tools as invocations with declared input/output, resources as content and prompts as requestable templates. Advertise only supported features. Resolve capabilities separately from permissions and operator approval. Treat tool descriptions, resource contents and returned text as untrusted.
3. Choose the existing appropriate transport. For stdio keep machine protocol output separate from diagnostics and terminate child processes cleanly. For an authorized HTTP service, validate the intended origin/authentication and use bounded request/response sizes, timeouts and cancellation.
4. Discover supported capabilities before invoking. Unknown or absent features yield a clear local incompatibility outcome. Use bounded retries with jitter for transient reads. For writes, retry only when idempotency or explicit reconciliation makes the side effect safe. Prevent duplicate session or delivery transitions.
5. Keep secrets, host-specific paths and platform details in scoped configuration. The competency, fixture contract and schema remain local. Mock the unavailable service to verify integration logic and label untested host capabilities.

## Acceptance and handoff

A fixture adapter exposes a list and a submit operation. The fake provider advertises list only: list succeeds, submit fails before invocation. A full fake simulates transient read timeout and later success, then an ambiguous submit timeout that requires reconciliation. Check wrong version, malformed result, denied identity, forbidden writes, data translation, and no credential leakage in trace. Test stop/cancel cleanup when owning a child process.

Return host/version and capability matrix, transport and auth map, schema translation, retry and cancellation policy, fixture evidence and untested live behavior. Coordinate with Kotone for contracts, Kanade for transaction/idempotency, Sae for permissions and Rinne for independent verification. Keep an owner-locked Simpul version unchanged unless the owner authorizes an upgrade.
