# Authn, authz and session security

Depth reference for the identity, authorization, session/token and least-privilege passes in [Workflow](WORKFLOW.md) step 3. Decision rules drawn from `superior-api-security` (authn/authz separation, three authorization levels, token/webhook lifecycle) and `xyeena-security` (server/DB enforcement over UI visibility; RLS needs live evidence).

## Authentication vs authorization

**Authentication proves who is calling. Authorization decides whether *this* caller may do *this* on *this* object, field, route and state.** A passing authn check is never evidence of authz. In review, name which of the two each check performs; a finding that an endpoint "has auth" but no object-scope predicate is an authz finding, not an authn one.

## Token and session validation

| Check | Pass condition | Common defect |
|---|---|---|
| Signature | Verified with the project's maintained library and a key from trusted config | `jwt.decode(token, verify=False)`; unsigned `alg:none` accepted |
| Algorithm | Pinned to an allowlist; never taken from the token header | `algorithms` read from `header.alg`, enabling key confusion / `none` |
| Key source | Issuer keys from trusted config/IdP JWKS with caching | `jku`/`x5u`/`kid` used to fetch attacker-supplied keys |
| Claims | `iss`, `aud`, `exp`, `nbf`, `iat`, required `sub`/`scope` validated | audience not checked → token for service A accepted by B |
| Clock skew | Bounded, deliberate | unbounded skew or none |
| Revocation | Defined for risk level; sessions invalidated on password reset / role removal / suspected compromise | logout only clears client cookie; server session survives |
| Replay | Single-use for reset/invite/OTP; rotation window for refresh | reusable password-reset link, static OTP |

Check in **code and effective config**. Framework defaults vary; verify the active configuration, not the docstring.

## The three authorization levels

Run all three; gaps cluster in the second and third.

1. **Object.** Every lookup/mutation is scoped to the authorized subject/tenant/relationship — ideally the query returns only authorized rows (`WHERE tenant_id = :current`). Loading globally then checking in code is acceptable but must be the single chokepoint. Test another subject's, another tenant's, a deleted subject's, and a guessed id.
2. **Function.** Each operation is authorized by role/scope/capability and **current resource state**, on the server. Cover alternate routes, `POST`/`PATCH`/`PUT`/`DELETE` variants, bulk and import/export endpoints, background jobs, webhooks, and older API versions. An admin action hidden in the UI but reachable by URL is a function-level bypass.
3. **Property.** Request/response schemas are explicit. The caller may set only fields the contract delegates; server-owned fields (`role`, `tenant_id`, `owner_id`, `price`, `status`, `balance`, `is_admin`, `approved_at`) are never bound from the body. The response serialises only permitted fields (no over-wide serialiser exposing password hashes, internal flags, other users).

### Mass-assignment and IDOR probes

- Send `{"role":"admin"}`, `{"tenant_id":"<other>"}`, `{"is_verified":true}` and observe whether they are ignored, rejected, or applied.
- Replace an id in a path with a foreign one and check status/body; a `403`/`404` with no data leak is pass, a `200` with foreign data is a cross-tenant finding.
- Try the privileged operation with a *valid lower-privilege token* (not just anonymous); many controls only reject the unauthenticated.

## Tenant isolation and RLS

Row-level security / scoped queries are a boundary only if enforced at the authoritative layer.

- Prefer DB-enforced RLS or a scoping chokepoint; an ORM filter applied inconsistently is bypassable via raw queries, jobs and admin tools.
- A matching RLS policy in source is **`SUSPECTED_RISK`, not proof**. Per `xyeena-security`: static policy shape ≠ live isolation. To claim isolation you need an authorized controlled test (test DB with two tenants) proving tenant A cannot read/write tenant B through every storage path (API, jobs, exports, admin).
- Service roles and migrations often bypass RLS (`BYPASSRLS`, owner role). Enumerate which identities bypass it and whether that is intended and least-privileged.
- Record which paths were covered; one negative test does not prove conformance across all storage paths.

## Session and browser credential handling

- Regenerate the session identity after login and privilege change (fixation).
- Cookie attributes per the actual deployment: `Secure`, `HttpOnly`, `SameSite` chosen with cross-site flows verified — not applied blindly, not omitted blindly.
- CSRF protection for state-changing requests when the browser attaches credentials automatically.
- Avoid long-lived bearer tokens in script-readable storage when a safer established architecture exists.
- Idle / absolute / privileged-action reauthentication timeouts set from product risk.

## Least privilege

- **User roles**: default-deny; each operation requires an explicit granted capability; no wildcard admin.
- **Service identities / API keys / CI**: scope to the specific resources and verbs needed; separate read and write; short-lived tokens; one identity per consumer. A CI runner that can read secrets for every environment is a finding.
- **DB roles**: app role without `SUPERUSER`/`CREATEROLE`; migrations separate from runtime.
- **Cloud/IAM**: no wildcard `Action` on wildcard `Resource`; no long-lived static keys where roles exist; condition keys narrow.
- Every privilege present but unused by the code paths is a least-privilege finding (shrink it), and every privilege needed but absent is an outage risk (note it for the owner, don't silently grant).

## Credential attack surfaces to test

For edge cases see `upstream/skills/superior-api-security/references/session-token-and-webhook-security.md`: refresh-token reuse/rotation, reset/invitation one-time credentials, signed-webhook raw-body verification, replay windows, key rotation overlap. For rate/abuse of login/OTP/reset see [Input and egress safety](input-output-and-egress-safety.md) §rate and abuse.

## Checklist

- [ ] Authn and authz identified separately at each boundary.
- [ ] Token: signature, pinned alg, trusted key source, claims, skew, revocation, replay.
- [ ] Object, function, property authorization tested (incl. bulk, export, jobs, other versions).
- [ ] Server-owned fields reject client mutation; responses minimal.
- [ ] Tenant isolation: enforcing layer named; RLS static match marked `SUSPECTED_RISK`; live test described.
- [ ] Sessions: fixation, cookie flags, CSRF, timeouts.
- [ ] Every identity least-privileged; bypassers of RLS enumerated.