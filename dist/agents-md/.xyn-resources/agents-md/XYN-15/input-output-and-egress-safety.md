# Attack surfaces: input, output and egress safety

Depth reference for the input/output/egress and abuse passes in [Workflow](WORKFLOW.md) step 3. Decision rules from `superior-api-security` (input/protocol bounds, SSRF, resource/cost controls, sensitive business flows) plus `xyeena-security` (trace hostile input to the sink; validate after decode/transform).

## Source-to-sink method

For each untrusted source, trace to every sink. A finding exists when a source reaches a sink without the sink's required control at the boundary where the sink lives.

| Sources (untrusted) | Sinks (must be controlled) | Sink-appropriate control |
|---|---|---|
| query/route params, JSON body, headers, cookies, filenames, uploaded file content | SQL / ORM raw | parameterised queries; no string-built SQL |
| webhook payloads, third-party API responses | shell / process spawn | argument arrays, no shell string; allowlist binaries |
| redirects, callback URLs, import URLs | template (server or client) | context-aware autoescaping; no `|safe`/`v-html` on input |
| client-owned ids, tenant/role fields | filesystem path | canonicalise, resolve, confine to base dir |
| deserialised data (pickle, YAML, Java serial) | HTTP client / URL fetch | allowlisted scheme/host/port, egress rules |
| URL fragments consumed by frontend | deserialiser / eval | safe parser (`safe_load`), no code-eval |
| LLM/model or retrieved content | log / telemetry | redaction before write |

Validate **after** decoding, decompression, transformation or deserialisation, since the representation changes. Validation proves shape and allowed values; authorization (see [authz](authn-authz-and-session.md)) still decides whether the caller may perform the change.

## Injection by context

- **SQL**: string concatenation/f-format into queries. Fix: parameter binding; for dynamic identifiers (table/column/order-by) map through an allowlist, never interpolate.
- **Shell/command**: `os.system`/`subprocess(..., shell=True)`/template with user data. Fix: exec with argv list; never let input pick the binary or flags.
- **Template**: server-side template injection and client-side XSS are the same class. Server: do not let input be parsed as template. Client: framework autoescape on, no raw-HTML sinks on input, CSP as defence-in-depth not primary.
- **Path traversal**: `open(base + user)` / `send_file(user)`. Fix: resolve and ensure the canonical path stays under the allowed root; reject `..` and absolute inputs after normalisation.
- **Deserialisation**: `pickle`, `yaml.load` (not `safe_load`), Java/PHP native serialise on untrusted bytes. Fix: safe parsers or signed/authenticated envelopes.
- **Header/log injection (CRLF)**: input flow into `Location`, `Set-Cookie`, or log lines. Fix: strip CR/LF, encode.

## SSRF and outbound requests

Any client-influenced URL — webhook target, image/import source, callback, redirect, proxy, link preview — is an outbound trust boundary.

Defences (combine, not choose one):

- Allowlist scheme (`https`), host/domain and port; default-deny.
- Block link-local/loopback/private/metadata ranges **after** DNS resolution, and re-check every redirect hop (`follow_redirects` off or each hop revalidated).
- Guard against DNS rebinding: resolve once, connect to the validated IP, disable re-resolution.
- Bound response size, redirect count, connect/total timeout.
- Do not reflect upstream bodies/headers/credentials to the client.
- Egress network rules at infra layer support the app policy (shared with Ritsuko).

A URL validation that only rejects the literal string `127.0.0.1` is `SUSPECTED_RISK`: test decimal/IPv6-embedded/`0.0.0.0`/`[::1]`/redirect/DNS variants supported by the parser.

## Uploads

- Validate by content, not by extension/client `Content-Type`.
- Bound size and decompressed size; cap archive expansion ratio (zip-bomb).
- Store outside the web root or in object storage with no execute; randomise names; never echo the filename into paths.
- Strip/regenerate images through a maintained library; treat EXIF/embedded docs as data.
- Serve with `Content-Disposition: attachment` and a non-sniffing content type for untrusted types.

## Resource and cost controls

Bound the work before allocating it, not by request count alone:

- body/upload size, decompressed size, archive expansion;
- records per page, export size, batch count, query depth/complexity;
- execution and upstream timeouts, concurrent work, queue depth, connections, memory;
- storage growth/retention;
- metered provider spend (email, SMS, identity verification, AI inference, payments) with provider-side spend caps.

## Rate and abuse

See `upstream/skills/superior-api-security/references/rate-limiting-and-abuse-controls.md`. A useful limiter defines: operation and harm; accounting identities (subject, tenant, target, source, operation); sustained/burst/concurrency; cost weights; counter store and distributed coordination; failure mode (fail-open amplification is a finding); rejection contract (`429`, `Retry-After`, no policy leakage); exemptions; telemetry. IP-only counts fail authenticated/distributed abuse. Sensitive flows — login, OTP, reset, invitation, signup, checkout, gift/promo redemption, posting, invite, export — need flow-level controls across related endpoints, not per-endpoint only. Avoid weaponisable permanent lockout; prefer friction, step-up, reversible suspension.

## Output safety

- Stable machine-readable errors; no stack traces, SQL, internal hostnames, secrets, token contents, or authorization-policy detail to the client.
- Consistent not-found vs forbidden behaviour where existence itself is sensitive (avoid enumeration oracles) — but do not over-collapse where it breaks legitimate API semantics; document the choice.
- Avoid timing or size oracles on secret comparisons (use constant-time compare).

## Checklist

- [ ] Each untrusted source traced to each sink; sink-appropriate control verified at that sink.
- [ ] Dynamic SQL identifiers allowlisted; no shell string composition.
- [ ] SSRF host validated after resolution and on each redirect; metadata/loopback/private blocked.
- [ ] Uploads validated by content, bounded, served safely.
- [ ] Work bounded before allocation; metered spend capped.
- [ ] Limiter covers identities, distributed state, failure mode, `429`; sensitive flows flow-level.
- [ ] Errors and timing do not leak internals.