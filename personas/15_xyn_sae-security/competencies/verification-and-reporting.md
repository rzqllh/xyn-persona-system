# Verification, exploitability evidence and reporting

Depth reference for [Workflow](WORKFLOW.md) steps 4–6. The test matrix adapts `superior-api-security` (`references/security-verification.md`); the evidence/verdict discipline adapts `xyeena-security` (`REVIEW_REQUIRED` over blanket `PASS`, result envelope). This file defines the evidence states, the severity model, and the report shape Sae returns.

## Evidence states

Use these labels literally; a reader must be able to tell how much was proven.

| State | Meaning | Allowed verdict contribution |
|---|---|---|
| `OBSERVED` | directly read in source/config or seen in tool output | supports a finding's existence/location |
| `EXPLOIT_CONFIRMED_LOCAL` | reproduced in an isolated local harness with synthetic data | supports High/Critical confidently |
| `EXPLOIT_CONFIRMED_LIVE` | reproduced against the real/authorized boundary | only with explicit authorization; label environment |
| `SUSPECTED_RISK` | static shape suggests the defect; not exercised (e.g. RLS rule present but untested) | finding may be reported, confidence capped |
| `INFERENCE` | deduced from observed evidence, not exercised | lower confidence; state the assumption |
| `UNVERIFIED` / `TOOL_UNAVAILABLE` | could not check | **never** counts as pass |
| `PROPOSAL` | recommended method/control, not yet present | remediation only |

A control that is `SUSPECTED_RISK`/`UNVERIFIED` cannot yield `SECURITY_CERT_PASS` for the finding it would prevent.

## Negative-test matrix (per changed/reviewed operation)

Adapt to the surface; not every row applies.

| Dimension | Representative cases |
|---|---|
| Identity | none, valid, expired, tampered, wrong issuer/audience, `alg:none` |
| Permission | correct scope, missing scope, lower role, cross-tenant role |
| Object | owned, another subject, another tenant, nonexistent, deleted, guessed id |
| Property | allowed, forbidden (`role`,`tenant_id`,`price`), unknown, sensitive-response |
| Method/media | expected, unsupported method/type, malformed body |
| Size/cost | boundary, just-over-max, oversized body, large page, batch, expensive query |
| State | valid, skipped step, replay, duplicate, concurrent |
| Dependency | timeout, invalid upstream, redirect, partial failure |
| Response | status, schema, cache, disclosure, correlation id |

Run the narrowest meaningful automated test in an isolated/local environment with synthetic identities. For a fix, assert the **expected denial and the permitted path** (so mitigation doesn't break legitimate use). Use `tools/secret_scan.py --json` for secret screens; quote its redacted output only.

## Severity scoring

Score each finding with **CVSS v3.1 base**: `CVSS:3.1/AV_/AC_/PR_/UI_/S_/C_/I_/A_`. State the metric inputs you assumed (network-reachable? authenticated attacker? user interaction?). Map the score:

| Score | Rating | Gate effect |
|---|---|---|
| 9.0–10.0 | Critical | `HARD_VETO` |
| 7.0–8.9 | High | `HARD_VETO` when reachable/exploitable |
| 4.0–6.9 | Medium | `PASS_WITH_LIMITATIONS` + remediation owner |
| 0.1–3.9 | Low | note |
| 0.0 | None | informational |

Do not let the verdict dictate the score; score first, then apply the gate. If inputs are uncertain, give the range and the assumption that moves it (e.g. "AC:H if attacker cannot control redirect target"). A secret already committed to a shared/public remote is treated as already-disclosed → at least High regardless.

## Verdict

- `SECURITY_CERT_PASS` — every in-scope boundary's controls `OBSERVED`/`EXPLOIT_CONFIRMED`; no open High/Critical.
- `HARD_VETO: <IDs>` — open Critical/High with reachable uncontrolled link, or actual secret leak / auth bypass / cross-tenant / unbounded SSRF.
- `PASS_WITH_LIMITATIONS` — only Medium/Low open, each with an owner and target.
- `BLOCKED` — missing authority, artifact, host, or owner decision for a criterion.
- `NOT_TESTED` — could not run; list the named evidence dependency.
- `TOOL_UNAVAILABLE / INCOMPLETE` — when a required evidence tool (gitleaks/osv-scanner/etc.) is absent; never upgrade this to `PASS`.

## Finding format

```
F-<n> <title>                                   [severity + CVSS vector]
Boundary: <trust boundary>   STRIDE: <letter>   State: <evidence state>
Location: <file:line | config key | route>      Confidence: high|med|low
Actor/Precondition: <who> + <auth level / feature / deployment needed>
Evidence: <sanitized excerpt, tool output, or controlled reproduction steps>
Attack path: <entry → … → sink → impact, mark the uncontrolled link>
Impact: <confidentiality/integrity/availability; data classes affected>
Remediation: <smallest control at the right layer>   Suggest owner: <specialist>
Verification to add: <negative test that proves the denial + permitted path>
```

Findings are ranked by severity then reachability. False positives get an explicit disposition (`FALSE_POSITIVE: reason`) rather than silent removal.

## Result envelope (return to Ritsuka)

```
mode: SCOPED_REVIEW | FULL_AUDIT_REQUESTED
inputScope: <paths/artifacts>   sourceRevision: <commit/branch>
hostToolsObserved: <gitleaks: present/absent, scanner run: yes/no, …>
actionsActuallyRun: <commands executed, in isolated env>
findings: [F-…]
threatTable: <boundary × STRIDE summary>
verdict: SECURITY_CERT_PASS | HARD_VETO: […] | PASS_WITH_LIMITATIONS | BLOCKED | NOT_TESTED
handoffs: <specialist -> what to fix>
residualRisk / unknowns: <what would change the verdict>
```

Execution-mode label per governance: `NATIVE` / `DIRECT_PROFILE` / `ASSISTED` / `NOT_VERIFIED`. Do not claim Rinne's independent review or Ritsuka's reconciliation as done.