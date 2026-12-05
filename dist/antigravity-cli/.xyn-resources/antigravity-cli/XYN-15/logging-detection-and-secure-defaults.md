# Logging, detection and secure defaults

Depth reference for the logging/detection and secure-defaults passes in [Workflow](WORKFLOW.md) step 3. Rules from `superior-api-security` (safe responses, security telemetry, browser-facing controls, error handling) and `xyeena-security` (unsafe defaults, failure modes). Detection must be *observable evidence*, not "we log".

## What to log (security-relevant)

- Authentication outcomes (success/failure, factor, subject — never the credential), lockout/limit events, MFA changes.
- Authorization denials and privilege changes (role granted/removed, scope changed) with actor and target.
- Secret/key lifecycle events (created, rotated, revoked, accessed where the store supports audit).
- Sensitive business actions (payments, exports, admin config, data deletion) with actor, tenant, resource id.
- Input rejected at the boundary (a spike is a signal), rate-limit trips, dependency/limiter failures.
- Each with a correlation id / trace id linking to the request, and the tenant/actor where policy allows.

## What must never be logged

Passwords, session tokens, refresh tokens, API keys, raw `Authorization` headers, reset/OTP artifacts, full PII where not needed, full request bodies containing secrets, cookies. Redaction must exist at the logger/serialiser layer (not per call-site), and be tested. A logging sink that records requests wholesale will leak `Authorization`/cookies unless filtered.

## Detection posture review

For each high-impact attack path from the threat model, ask: *if this happened, what record exists, and would it be noticed?* A path with no attributable record, or a record nobody watches, is a detection gap:

- **Repudiation (STRIDE R).** Privileged/destructive actions without actor id and tamper resistance → `R` finding.
- **Low-and-slow abuse.** Per-request limits without aggregate/velocity alerting miss distributed attacks.
- **Silent failure.** Fail-open on limiter/secret-store/verifier failure that log nothing is both an availability and a security gap.
- **Log integrity.** Append-only or WORM where audit matters; separate access from the app that emits it where feasible.

## Secure defaults

Review the *effective* configuration, since framework and cloud defaults drift and the code may not show the deployed value.

### Cookies and sessions
`Secure`, `HttpOnly`, `SameSite` chosen with the verified cross-site flow; scoped `Path`/`Domain`; no token in `localStorage` where a safer architecture exists.

### CORS
No `Access-Control-Allow-Origin: *` together with `Allow-Credentials: true`; origin reflected only from an allowlist; `Vary: Origin`. Wildcard-origin read of authenticated data is a cross-origin leak.

### Security headers
- `Content-Security-Policy` without `unsafe-inline`/`unsafe-eval` where feasible (defence-in-depth against XSS, not the primary fix — see [input/egress](input-output-and-egress-safety.md)).
- `Strict-Transport-Security` on TLS sites; `X-Content-Type-Options: nosniff`; `Referrer-Policy`; framing protection (`frame-ancestors`/`X-Frame-Options`) where clickjacking matters.
- These are headers at a layer (edge/app); confirm they are present on responses, not just configured somewhere unused.

### Transport and TLS
TLS required for credential transport; no `verify=False` / disabled cert validation on outbound calls; minimum protocol version per project policy. Outbound calls to internal services using public CA settings (or vice-versa) is a config finding.

### Errors and verbose modes
Debug mode / stack traces disabled in production; generic error bodies with correlation id; no source maps or debug endpoints exposed; `NODE_ENV`/`DEBUG`/`FLASK_ENV` not left in development in prod. Default admin accounts and seeded demo credentials disabled/rotated.

### Fail-open vs fail-closed
For each security-relevant dependency (token verifier, rate limiter, secret store, policy engine, DB policy), decide the intended failure behavior and verify it. **Fail-open on auth/authorization** (e.g. "if the policy engine is down, allow") is a Critical-class default. Local in-process fallbacks can multiply effective allowances — acceptable only when an upper layer caps it, otherwise documented and bounded.

### Browser/client defaults
No secrets or internal URLs in client bundles; third-party scripts reviewed and integrity-pinned where possible; postMessage `origin`/`targetOrigin` checked; `dangerouslySetInnerHTML`/`v-html`/`innerHTML` with input is an XSS sink.

## Checklist

- [ ] Security events logged with actor/tenant/correlation; redaction at logger layer and tested.
- [ ] No secrets/PII/tokens in logs, errors, traces, analytics, crash reports.
- [ ] Each high-impact attack path has an attributable record and an alert/owner.
- [ ] Repudiation gaps of privileged actions identified.
- [ ] Cookies, CORS, headers, TLS, error verbosity, debug flags verified on effective config.
- [ ] Fail-open vs fail-closed behaviour of each security dependency stated and checked.
- [ ] No secrets/internal URLs in client bundle; client HTML sinks reviewed.