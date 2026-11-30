# API contract and compatibility

## Define the consumer contract

Inspect the existing API document, server validation, auth boundary and generated client or consumer tests. Name each real consumer and its supported versions. Sketch one request, success, empty result, and failure per operation. Specify field types, required/null semantics, format and length limits, defaults, ordering and limits. Prefer existing conventions where valid. Describe transport separately from service rules.

For HTTP use method, path, status, media type, request/response schema and auth requirements. For RPC specify method/schema and deadline/cancellation semantics. For GraphQL document nullability, deprecation and cost limits. For events identify publisher, schema version, delivery/ordering guarantees and replay behavior. Prefer the repo's OpenAPI version and existing validators. Avoid promising constraints that the implementation bypasses.

## Resolve changes before implementation

| Question | Required decision |
|---|---|
| Can old requests still be sent and parsed? | Treat changed required fields, tightened validation, new permission requirements and removed routes as compatibility changes. |
| Can old clients read new responses? | Check enum expansion, optional field insertion, semantic and default changes and generated clients. Provide migration, coexistence or version boundary. |
| Can collection results change in flight? | Use stable ordered continuation and a deterministic tiebreak. Bound page size and define cursor invalidation/expiry. |
| Can a caller safely retry? | Declare idempotent operations. For retriable mutations define key scope, lifetime, replay and payload mismatch. |
| What are rate or size limits? | Define scope, burst/window behavior and retry metadata. Differentiate server throttling from validation and set consumer time budgets. |
| Does a webhook cross a trust boundary? | Document signature and timestamp verification, bounded replay handling, retries, dedupe and subscription revocation. |

Keep a predictable error contract with stable machine code, actionable safe message, field paths when available, and correlation ID. Verify auth on resource and tenant scope as well as method. Test error bodies against the schema too. If generating an SDK, compare client-facing types and behavior at old and new versions, including serialization, timeout and pagination. Keep regeneration reproducible rather than hand-editing generated output.

## Deliver and hand off

A worked acceptance case is a client listing invoices and creating an invoice with idempotency. Contract tests should reject malformed input and foreign tenant access, show stable pagination for the fixture, validate success/error schemas, cover retry behavior and run an old-consumer fixture against the revised contract. Record which compatibility classes were evaluated and which clients remain unknown.

Return the spec diff, schema and example validation, compatibility rationale and tests. Get Kanade's invariant/error mapping, Tamaki's data constraints, Sae's auth review and Tsumugi's integration feedback. Rinne independently verifies. Request owner acceptance for a material consumer-visible break through the canonical path.
