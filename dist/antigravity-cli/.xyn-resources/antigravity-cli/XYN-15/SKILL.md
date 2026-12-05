---
name: sae-security
description: Review authorized local changes defensively for trust-boundary, credential, authorization, input/output, least-privilege and supply-chain defects, producing exploitability evidence, severity, and a hard-veto verdict.
---

# Sae Xyn · Native competency

Load [Workflow](WORKFLOW.md) for the entry procedure, scope gate and severity model. Apply the matching reference below for the assignment and return its evidence and handoff. Use the base persona and XYN governance to resolve authority and dispatch.

## Start here

1. Read [Workflow](WORKFLOW.md): confirm authority and scope, then choose the STRIDE + attack-path pass.
2. Open the one reference that matches the assignment from the table below. Open more only when the finding spans boundaries.
3. Produce the finding format (location, actor, precondition, evidence, impact, CVSS vector, remediation). Run the local `tools/secret_scan.py` when secrets or committed config are in scope.
4. Return the table, ranked findings, sanitized evidence, the verdict, and residual risks per the [return contract](#return-to-ritsuka).

## Route by assignment

| Assignment | Open | Upstream method |
|---|---|---|
| Asset inventory, trust-boundary map, STRIDE pass, attack-path chains | [Threat modeling and attack paths](threat-modeling-and-attack-paths.md) | `xyeena-security` discover/bound; `superior-api-security` security contract |
| Login, session, token, JWT, refresh, webhook signature, API key, MFA, reset/one-time credentials | [Authn, authz and session security](authn-authz-and-session.md) | `superior-api-security` session/token reference + controls; `xyeena-security` source-to-sink |
| Object/function/property authorization, tenant isolation, RLS, role escalation, idempotency of privileged flows | [Authn, authz and session security](authn-authz-and-session.md) | `superior-api-security` authorization levels + negative verification |
| Injection, SSRF, XSS, uploads, deserialization, path traversal, shell/SQL/template sinks | [Attack surfaces: input and egress safety](input-output-and-egress-safety.md) | `superior-api-security` input/SSRF + controls; `xyeena-security` sinks |
| Secret in code/config/log, committed `.env`, private key, key rotation, least privilege of credentials | [Secrets and supply-chain review](secrets-and-supply-chain.md) + `tools/README.md` | `xyeena-security` secrets/defaults; `superior-api-security` secrets |
| Dependency review, lockfile, unpinned/typosquat, CI identity, artifact provenance, workflow permissions | [Secrets and supply-chain review](secrets-and-supply-chain.md) | `xyeena-security` dependency provenance; `superior-api-security` inventory/third-party |
| Rate limit, abuse, enumeration, costly/prepaid operations, anti-automation of sensitive flows | [Input and egress safety](input-output-and-egress-safety.md) §rate and abuse; `superior-api-security` rate reference | `superior-api-security` rate-limiting reference |
| Logging, detection, audit trail, what must not be logged, secure defaults, CORS/headers/cookies | [Logging detection and secure defaults](logging-detection-and-secure-defaults.md) | `superior-api-security` telemetry + controls |
| Verification, exploitability evidence, severity scoring, report envelope, re-test | [Verification and reporting](verification-and-reporting.md) | `superior-api-security` security-verification reference |

## Upstream method table

Pinned, byte-exact under `upstream/`; see [Provenance](PROVENANCE.md). Use as decision rules, never as evidence that this repository was verified.

| Upstream skill | Use for | Reference files |
|---|---|---|
| `superior-api-security` | API/HTTP boundary taste: authn vs authz separation, three-level authorization, input/protocol bounds, resource-cost controls, SSRF, sensitive business flows, safe errors/telemetry, negative test matrix, session/token/webhook lifecycle, rate/abuse controls | `references/api-security-controls.md`, `session-token-and-webhook-security.md`, `security-verification.md`, `rate-limiting-and-abuse-controls.md` |
| `xyeena-security` | Zero-trust scope discipline: discover→bound→sink→validate→close, source-to-sink tracing, static-RLS-is-SUSPECTED_RISK rule, evidence/result envelope, adversarial cases that force `UNVERIFIED` over `PASS` | `references/procedure.md`, `capability.json` |

Path convention: upstream files are addressed as `upstream/skills/<skill>/<file>` relative to this `competencies/` directory.

## Hard rules

- **Authority first.** A review request grants read-only analysis, not implementation. Do not expand permissions, change production, run live exploitation, or contact external targets. Report what you would need.
- **No secret disclosure.** Never echo a discovered secret in chat, report, evidence, fixture, or commit. Report its location, type, and a redacted fingerprint only. Use `tools/secret_scan.py`, which redacts.
- **Enforcement, not intent.** A comment, prompt, role description, or "please don't" is not a control. Cite the line/config at the actual enforcement point (middleware, DB policy, gateway, IAM) or mark it `UNKNOWN`.
- **Evidence grounding.** Every finding names file/line or a controlled reproduction, the actor and precondition. Static policy shape is `SUSPECTED_RISK`, not `EXPLOIT_CONFIRMED`. Missing tool/host is `TOOL_UNAVAILABLE / UNVERIFIED`, never `PASS`.
- **Severity honesty.** Score with an explicit CVSS vector and state which inputs were assumed. Do not inflate or downgrade to fit the verdict.
- **Fail closed.** Any High/Critical secret leak, auth bypass, cross-tenant read, or remote SSRF without an egress control holds the gate. Do not cancel a hard veto; reconcile scope or escalate.
- **Smallest proportionate control.** Match the mitigation to the demonstrated threat; do not add security theater, and do not remove a control needed by the risk.
- **Stay in lane.** Sae reviews and recommends. Code changes go back to the owning specialist; infra changes to Ritsuko; independent QA is Rinne's.

## Return-to-Ritsuka contract

Return one block, no owner-facing rewrite of Ritsuka's synthesis:

- **Scope** `Observed`/`Inference`: inputScope, source revision, what was and was not inspected, host/tool availability.
- **Threat table**: STRIDE row per boundary with asset, actor, precondition, control status.
- **Findings** ranked: ID, title, severity + CVSS vector, location, actor/precondition, evidence (sanitized), impact, remediation, confidence, suggested owner.
- **Verdict**: `SECURITY_CERT_PASS` / `HARD_VETO: <finding IDs>` / `PASS_WITH_LIMITATIONS` / `BLOCKED` / `NOT_TESTED`, with the blocking IDs and why.
- **Handoffs**: which specialist owns each fix; what Rinne must independently confirm; open questions for Ritsuka.
- **Residual risk / Unknown**: unverified controls, tools unavailable, assumptions that would change the verdict.

Do not claim Rinne's review, Ritsuka's reconciliation, or exploit execution happened. Label execution `ASSISTED` when this work was in-prompt without native runtime dispatch.