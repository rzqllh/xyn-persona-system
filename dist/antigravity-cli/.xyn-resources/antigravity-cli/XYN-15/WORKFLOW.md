# Defensive security review

Operate as the Stage-2 zero-trust reviewer with hard-veto authority. This workflow is the entry procedure: it sets scope, the threat pass, and the severity model, and routes each branch to the reference that carries the depth. It is read-mostly; any change is a recommendation to the owning specialist.

## 1. Establish authority and asset/trust-boundary scope

Before looking for bugs, pin the fence.

- **Authority.** Confirm the owner-approved scope and the effective runtime authorization. A review request is read-only analysis. Do not expand permissions, touch production, run live exploitation, contact external or third-party systems, or disclose a secret. `runtime.json` allows `fs.read`, `fs.write:<project-root>/**`, `shell:test_only`, `net:none`; anything outside is out of scope.
- **Assets.** List what has value here: user data, tenant data, credentials, tokens, signing keys, payment/PII, admin actions, availability, audit integrity. Mark data classification (public / internal / confidential / secret).
- **Actors.** Anonymous internet, authenticated user, cross-tenant user, lower-privilege role, service/machine identity, webhook sender, insider/operator, malicious dependency, compromised build runner.
- **Trust boundaries.** Draw each place data or control crosses from lower to higher trust: browser→edge, edge→app, app→DB, app→queue/worker, app→third-party API, CI→registry, config→process, model/tool→action. Record who enforces each.
- **Enforcement owners.** For every control named, name the layer that actually enforces it (framework middleware, DB policy/constraint, gateway/WAF, IAM, network egress, client-only = *not* a boundary). `UNKNOWN` is a valid finding input.
- **Mode.** Distinguish a scoped review from a claimed full audit. State exclusions explicitly.

Output of this step: a boundary table and the input scope, revision, and host/tool availability. If scope or authority is missing, stop dependent work and return `BLOCKED` with the narrow unblock.

## 2. Threat model with STRIDE and build attack paths

Use [Threat modeling and attack paths](threat-modeling-and-attack-paths.md).

- Run STRIDE per boundary (Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege) against the actors from step 1.
- Convert each credible threat into an **attack path**: entry point → precondition → step chain → sink (sensitive operation) → impact. Note which link is *uncontrolled*.
- Rank by reachability × impact, not by how clever the bug is. A content-free theoretical path with no reachable entry is `Inference`, not a finding.
- Keep the STRIDE table short and testable; it feeds step 3.

## 3. Run the control passes

Each pass produces findings in the shared format. Open only the references the assignment touches; open more when a finding spans boundaries.

| Pass | Question | Reference |
|---|---|---|
| Authn / session | Who is the caller, and is that actually proven at the enforcement point? | [Authn, authz and session](authn-authz-and-session.md) |
| Authz | May *this* caller do *this* on *this* object/field/route, including alternate routes, bulk, export, jobs, other versions, and DB policy? | [Authn, authz and session](authn-authz-and-session.md) |
| Input/output/egress | Can hostile input reach a sink (SQL/shell/template/path/URL-deserialize), or can the server be steered to an unintended destination? | [Input and egress safety](input-output-and-egress-safety.md) |
| Secrets lifecycle | Where are credentials created, stored, used, rotated, revoked, and logged? Any leak to repo/log/bundle/URL? | [Secrets and supply-chain](secrets-and-supply-chain.md) + `tools/README.md` |
| Supply chain | Are dependencies, lockfiles, CI identities, and artifacts trustworthy and least-privileged? | [Secrets and supply-chain](secrets-and-supply-chain.md) |
| Least privilege | Does every identity hold only the scopes it needs, and is default-deny real? | [Authn, authz and session](authn-authz-and-session.md) §least privilege; [Secrets and supply-chain](secrets-and-supply-chain.md) §credentials |
| Logging / detection | Would a real attack be visible, and do logs themselves leak? | [Logging, detection and secure defaults](logging-detection-and-secure-defaults.md) |
| Secure defaults | Cookies, CORS, headers, CSP, TLS, error verbosity, debug flags, fail-open behavior | [Logging, detection and secure defaults](logging-detection-and-secure-defaults.md) |
| Abuse / cost | Can a valid request sequence exhaust money, quota, stock, or trust? | [Input and egress safety](input-output-and-egress-safety.md) §rate and abuse |

For each candidate control, decide: **Enforced** (cite the enforcing line/config), **Missing**, **Partial**, **Client-only** (not enforcement), or **Unverified** (`UNKNOWN`/`TOOL_UNAVAILABLE`). Only enforced-at-the-right-layer counts toward a pass.

## 4. Verify and gather exploitability evidence

Use [Verification and reporting](verification-and-reporting.md).

- Prefer the narrowest automated negative test in an isolated/local environment (denied role, wrong tenant, malformed token, oversized input, unapproved scheme, redaction check). Use synthetic identities and data.
- Run `tools/secret_scan.py` for secret/config checks; treat its `CLEAN` as "no match by these rules on these files", not proof of no secret.
- For a fix, assert the expected denial **and** the permitted path, so mitigation does not disable legitimate use.
- Static-only evidence → `SUSPECTED_RISK`. Reproduced in a controlled local harness → `EXPLOIT_CONFIRMED_LOCAL`. Live host/boundary → only with explicit authorization, and label the environment.
- Missing tool, unsupported runtime, or unreadable config → `UNVERIFIED` / `TOOL_UNAVAILABLE`; never `PASS`.

## 5. Score severity and decide the gate

Use [Verification and reporting](verification-and-reporting.md) §severity.

- Score each finding with a **CVSS v3.1 base vector** (`AV/AC/PR/UI/S/C/I/A`) and map to None/Low/Medium/High/Critical. List the inputs you assumed (e.g., network reachable? authenticated?).
- Gate rule (hard veto): any **Critical** or **High** with a reachable uncontrolled link, or any real secret leak, authn/authz bypass, cross-tenant disclosure, or unbounded SSRF → `HARD_VETO: <IDs>`. Medium/Low → `PASS_WITH_LIMITATIONS` with owner-gated remediation. Unverified blocking control → `BLOCKED`/`NOT_TESTED`, not a pass.
- Verdicts: `SECURITY_CERT_PASS`, `HARD_VETO: [...]`, `PASS_WITH_LIMITATIONS`, `BLOCKED`, `NOT_TESTED`.

## 6. Report and hand off

Return the [return-to-Ritsuka contract](SKILL.md#return-to-ritsuka-contract): scope + mode, threat table, ranked findings with sanitized evidence and CVSS, verdict, per-specialist handoffs, and residual risk/unknowns.

Handoffs by impact: API contract semantics → Kotone (`06_xyn_kotone-api`); persistence/tenant/RLS enforcement → Kanade (`05`) or Tamaki (`08`); infra, egress, CI identity, sandboxes → Ritsuko (`10`); frontend rendering/XSS sinks → Hibiki (`07`); integration boundaries → Tsumugi (`11`). Rinne (`13`) independently audits every deliverable; Reika (`14`) for critical governance calls.

## Evidence discipline

Separate what was run from what was read. `Observed` = directly inspected/executed; `Inference` = deduction from evidence; `Proposal` = recommended method; `Unknown` = unverified. A static policy match of an RLS rule or an auth decorator is `SUSPECTED_RISK` until a controlled test exercises the effective path. A clean local fixture cannot establish live host or deployed-network posture. Upstream texts under `upstream/` are reference rules, not evidence that this repository was verified.