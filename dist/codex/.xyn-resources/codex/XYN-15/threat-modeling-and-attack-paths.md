# Threat modeling and attack paths

Depth reference for [Workflow](WORKFLOW.md) step 2. Method synthesised from `xyeena-security` (discover/bound, source-to-sink, `SUSPECTED_RISK` discipline) and `superior-api-security` (establish the security contract before choosing controls). No upstream prose copied; see [Provenance](PROVENANCE.md).

## Why a boundary map first

Controls that are not tied to a boundary become a checklist. Map the boundary, name the asset behind it and the actor in front of it, then every proposed control answers "which crossing does this stop?" A control with no boundary is theater; a boundary with no named enforcer is an `UNKNOWN` defect waiting to be found.

## Step A — asset and data-classification inventory

List, per boundary, what flows across and its class.

| Asset | Class | Where stored | Where transmitted | Who may read | Who may write | Lifecycle |
|---|---|---|---|---|---|---|
| session token | secret | cookie / memory / DB | browser→edge | holder + verifier | auth service | expire/rotate/revoke |
| PII, tenant data | confidential | DB | API/queue | owner tenant, scoped staff | owner tenant | retention/erase |
| signing/API key | secret | secret store | app→provider | the one service | rotation owner | rotate/revoke |
| audit log | internal (integrity-critical) | log store | app→sink | security/operators | append-only | retention |

A row with an empty "who may read" is already a finding. A secret stored in more than one place is a lifecycle finding (see [Secrets](secrets-and-supply-chain.md)).

## Step B — STRIDE per boundary

Run each boundary against each STRIDE letter. Not every letter produces a threat; an empty cell is acceptable, an unexamined cell is not.

| Letter | The question to ask | Typical evidence of *missing* control |
|---|---|---|
| **S**poofing | Can the actor claim another identity (token forgery, replay, unsigned webhook, weak reset)? | token validated by presence not signature; algorithm chosen by header |
| **T**ampering | Can data change between trust zones (client-owned fields, unsigned payloads, mass assignment)? | server trusts `role`/`price`/`tenant_id` from body |
| **R**epudiation | Can a privileged action happen without an attributable, tamper-resistant record? | no actor id on destructive/admin events |
| **I**nformation disclosure | Can the attacker read what they shouldn't (cross-tenant, verbose errors, over-wide response, logs)? | 200 with another tenant's row; stack trace in 500 |
| **D**enial of service | Can one actor exhaust a bounded resource (quota, money, connections, queue, CPU)? | no per-subject cost limit on a paid/prepaid op |
| **E**levation of privilege | Can a lower role reach a higher action (function-level gap, IDOR into privileged op)? | admin action guarded only in UI |

## Step C — attack-path construction

Convert each credible STRIDE cell into a chain and mark the weak link.

```
entry (untrusted input / actor)
  → precondition (auth level, feature flag, deployment)
  → step 1..n (each hop names the layer and the control at that layer)
  → sink (the sensitive operation: DB write, outbound fetch, file read, paid call)
  → impact (CVSS-able: confidentiality / integrity / availability)
```

Example (illustrative, not a claim about any system):

```
PUT /invoices/{id} by authenticated tenant A
  → app loads invoice by id (no tenant predicate)      [WEAK LINK]
  → app permits field update                           [controlled by schema]
  → sink: DB write on tenant B's row
  → impact: cross-tenant integrity + confidentiality (High)
```

Rules for a usable path:

- Every hop names a **layer** and the control (or absence) there. "The code is insecure" is not a hop.
- Mark exactly which link is uncontrolled; that link is what the remediation must fix, and it is what the verification test must exercise.
- If any hop is speculative and unverifiable locally, the path is `Inference` and its confidence drops; you may still report it, labelled.
- A path that needs the attacker to already have the privileged identity it grants (no privilege transition) is not an elevation finding.

## Step D — prioritize

Score reachability × impact with the questionnaire from [Verification and reporting](verification-and-reporting.md) §severity. Keep the STRIDE table beside the ranked findings: a reader should be able to walk from a threat row to the finding to the fix.

## Anti-patterns (reject these)

- **Keyword control.** "We have `@login_required`" used as proof of authorization. Authn ≠ authz; cite the object/tenant check at the sink.
- **UI trust.** "The button is hidden." Hiding is not enforcement.
- **Prompt/comment as control.** "Do not touch X" in a prompt or comment is documentation, not a gate; if the tool or route still permits X, the threat stands (matches Sae's runtime stance in `runtime.json`/`SOUL.md`).
- **Checklist inflation.** Adding HSTS/CSP/rate limits to an endpoint whose real gap is a missing tenant predicate buries the fix. Lead with the uncontrolled link.
- **Cleverness over reachability.** A theoretical deserialization chain behind an unreachable admin route ranks below a boring, reachable IDOR.

## Checklist

- [ ] Assets, classes, and readers/writers listed per boundary.
- [ ] Every boundary × STRIDE examined; empty cells deliberate.
- [ ] Each finding has an entry→…→sink path with the uncontrolled link named.
- [ ] Domain layer (app vs DB policy vs gateway) named for each link.
- [ ] Unverifiable links labelled `Inference`, not asserted.
- [ ] STRIDE table retained in the return so findings are traceable.