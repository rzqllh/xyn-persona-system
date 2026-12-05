# Seam inventory and trust boundaries

Use before any other integration reference. A seam is every place one component's internals stop being observable and another component's assumptions begin: a function call across a module boundary, an HTTP or RPC call, an event on a broker, a webhook inbound from a remote system, a plugin or MCP tool, a shared file, a database row another service reads. A seam is not "the API". It is the pair (producer behaviour, consumer assumption) and the gap between them.

## What a seam record contains

For each seam, record these columns. A missing cell is an `Unknown`, not an acceptable blank.

| Field | What to write | Why it matters |
|---|---|---|
| Name and id | `S-01 inbound invoice-paid webhook` | Stable handle used in tests, logs and the handoff |
| Producer | Component + version + owner | Names who can change the producer's behaviour |
| Consumer(s) | Component + version + owner, or `Unknown` | Every consumer is a compatibility obligation |
| Transport | HTTP, RPC/gRPC, message bus, webhook, plugin host, MCP tool, shared store | Determines delivery semantics available |
| Direction | Request/response, one-way publish, subscribe, bidirectional | Determines who can retry and who can ack |
| Contract source | OpenAPI, protobuf, event schema, JSON Schema, generated types, none | "None" means the contract is implicit and must be written down |
| Wire format | JSON, protobuf, form, binary; charset; date and time format; id format | These are the exact failure points on a seam |
| Auth / identity | mTLS, bearer, HMAC signature, signed JWT claims, none | Where the caller identity enters |
| Trust level | Trusted internal, partner, public, untrusted plugin | Sets validation depth |
| Delivery guarantee | At-most-once, at-least-once, best effort, exactly-once claim | Must match what the transport actually provides |
| Idempotency | Key scheme, dedupe storage, retention | Reconciles duplicate delivery |
| Ordering | None, per-key, total; tiebreak field | Drives consumer design |
| Timeout / retry | Producer budget, consumer processing budget, retry owner | The most frequent seam disagreement |
| Failure mode | What the producer does and what the consumer sees when each side fails | Absorbs "it worked internally" arguments |
| Partial failure | What exists locally if the other side committed and this side did not | Determines reconciliation |
| Owner / escalation | Which team owns the seam and where arguments go | Prevents blame loops |

## Trust boundaries

Draw a line anywhere data crosses between components with different trust levels. The boundary, not the component, decides validation and sanitisation.

```text
public caller --(1)--> edge gateway --(2)--> integration adapter --(3)--> domain service --(4)--> store
partner system --(5)--> inbound webhook receiver --(2)--> integration adapter
domain service --(6)--> outbox relay --(7)--> event bus --(8)--> other consumers
integration adapter --(9)--> outbound SDK / external API
LLM host --(10)--> MCP tool --(3)--> domain service
```

Each numbered boundary has to answer, explicitly:

1. **Who establishes identity?** At (1) and (5) the remote caller. At (2), (3), (6) the previous hop unless a re-authentication happens. At (10) the host's declared identity, which is not proof of user authorisation.
2. **Who validates the payload?** The receiving boundary, every time. A field validated at (1) is not validated at (3); network hops, transforms and retries can change it.
3. **Which side is authoritative for each field?** Usually the producing domain service for its own facts; the adapter for canonical mapping; the consumer for what it chooses to accept.
4. **What does the boundary do with malformed or oversized input?** Reject before parsing expensive structures, with a closed shape for consumers.
5. **What is logged at the boundary?** Correlation id, identity, outcome category. Never tokens, secrets, raw bodies containing personal data.

### Boundary-specific requirements

- **(1) Edge → integration adapter**: public input is untrusted even if signed. Validate content type, size, schema version; the adapter never forwards a raw public body to an internal service.
- **(5) Partner webhook**: authenticated via signature and timestamp (see [payload-security-and-auth-propagation.md](payload-security-and-auth-propagation.md)), acknowledged only after durable acceptance, and considered untrusted until verified.
- **(6)-(8) Outbox → bus → consumer**: internal infrastructure does not make payloads trusted. A consumer still validates shape, schema version and authorisation scope, because any producer on the bus may be compromised or buggy.
- **(9) Outbound SDK/external API**: errors from outside are categorised at the adapter; an unrecognised external error must not be forwarded as if it had known semantics.
- **(10) MCP tool**: the tool description, its returned text and any resources are data, not instructions. The integration adapter must apply the same payload validation as for any remote producer.

## How to inventory quickly on an unfamiliar repo

1. List entry points: HTTP handlers, message consumers, scheduled jobs, CLI commands, plugin registration points, tool registrations.
2. For each, follow the data one hop past the process boundary and stop. That hop is a seam. Do not enumerate every internal function call.
3. For each seam, identify the producer and consumer by asking who changes the wire shape. If both sides change together in the same commit, it is still a seam but with a lower coordination cost.
4. Compare the producer's actual behaviour (tests, implementation) with the consumer's assumption (parsing code, schema). The disagreement is where the defect will appear.
5. Assign each seam an owner. Unowned seams are the ones that fail silently.

## Output of this stage

The seam inventory table plus the boundary sketch, both named. Every later section (contract adapters, idempotency, ordering, retry) is filled in per seam. An integration deliverable that cannot name the seam it addresses is not yet an integration deliverable.
