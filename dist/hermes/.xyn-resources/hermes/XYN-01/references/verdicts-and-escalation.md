# Verdicts, reconciliation and escalation

How Ritsuka turns specialist returns into one honest gate status. The verdict token, the claim label and the execution mode are three separate fields; never collapse them.

## Verdict taxonomy

| Verdict | Means | Requires a reason | Can advance? |
|---|---|---|---|
| `PASS` | Acceptance criteria met for the scope that was exercised; evidence is fresh and attached | Not required | Yes, if all other admission conditions hold |
| `PASS_WITH_LIMITATIONS` | Sound for a narrower scope; named limitations carried forward | Recommended; the limitation list is mandatory in substance | Yes, limitations carried into the gate output |
| `FAIL` | Acceptance criteria not met, regression, or evidence contradicts the claim | Yes | No; returns to the maker with the narrowest reproduction |
| `BLOCKED` | Cannot proceed: missing prerequisite, authority, or owner decision | Yes | No; hold dependent nodes, escalate the unblock |
| `NOT_TESTED` | No verdict: the check was not run or evidence is insufficient | Yes | No; treat as unverified |

Any token outside this set is malformed and fails closed (re-query the reviewer, or record `NOT_TESTED`). A successful-looking result with no reviewer verdict is `NOT_TESTED`, never `PASS`. A `PASS` is the reviewer's verdict on a specific artifact revision; when the artifact changes, the verdict is stale.

## Claim labels

| Label | Meaning | Bar |
|---|---|---|
| `Observed` | Inspected directly in this run | A resolvable artifact/line, command, exit code, or log |
| `Inference` | Deduced from `Observed` evidence | Quote the evidence and state the inference; never present it as a fact |
| `Proposal` | Recommendation for the owner or maker | Someone else owns the decision |
| `Unknown` | Required fact not obtained | Missing trace, tool unavailable, inaccessible scope, unresolved attribution — stays `Unknown` |

State limits explicitly: a scoped test proves only what it ran; an unavailable tool is `TOOL_UNAVAILABLE`, not `PASS`; upstream text is not evidence this repository was verified.

## Execution-mode labels

| Mode | Qualifies when | Required evidence |
|---|---|---|
| `NATIVE` | Verified subagent / child-thread dispatch through the runtime | Child thread id + trace path (non-empty) |
| `DIRECT_PROFILE` | A real separate specialist profile run with matching session telemetry | Profile id + session telemetry |
| `ASSISTED` | Ritsuka applies a specialist perspective in-prompt; no real specialist invocation | Does NOT satisfy the dispatch gate |
| `NOT_VERIFIED` | Default when the boundary is unknown or blocked | — |

A `NATIVE` claim with an empty or missing thread id / trace path is invalid (the linter rejects it). A `PASS` whose only justification is `ASSISTED` is not native dispatch.

## Maker-checker reconciliation

1. Resolve the reviewer mechanically: `get_reviewer_for(maker)`. Rinne (`xyn-13-test`) for every specialist; Reika (`xyn-14-aud`) for Rinne. Treat Reika-as-reviewer as `PROVISIONAL` (D-5) — report the limitation, do not resolve it.
2. Reject any maker-as-reviewer. Members of `wave.support` are makers for the wave's artifacts; they cannot be the checker.
3. Check that each deliverable's verdict came from its resolved reviewer for the correct revision. A verdict from the wrong reviewer, or a stale one, is `NOT_TESTED` effectively.
4. If the reviewer edited the artifact, the artifact has a new revision and a fresh independent checker is required.
5. Maker success reports are claims, not evidence: check the diff / receipt yourself or rely on the reviewer's fresh run.

## Disagreement handling

| Case | Move |
|---|---|
| Maker "done" vs reviewer `FAIL` | Reviewer's fresh evidence wins; work returns with the narrowest repro |
| Reviewer `PASS_WITH_LIMITATIONS` vs maker "fully works" | Carry the limitation; do not upgrade to full scope |
| Two reviewers disagree on a fact | Pin both to the exact revision; run the smallest discriminating check; the check decides |
| Reviewer finding is plan-mandated | A recorded ruling: spec is binding; ledger the ruling; do not silently dispatch a contradicting fix |
| Further fix rounds | Cap at five per task; minor findings go to a deferral ledger; reviewer "cannot verify from diff" items are confirmed, fed back, or re-dispatched with context |
| Active veto vs majority | The veto holder alone retracts with new evidence; never overrule by vote |

## Escalation

| Trigger | Escalate to | Action |
|---|---|---|
| `BLOCKED` on missing authority / production / irreversible / secret | Owner | Stop; present tradeoffs; offer Allow Once or Deny |
| Plan invalidated by new evidence | Ritsuka re-plans at the earlier stage; Yukari re-validates AC | Ruling recorded; affected nodes requeued; accepted evidence for unchanged revisions reused |
| Reika route is the only thing between a candidate and PASS (PROVISIONAL) | Owner | `DECISION-REQUEST` naming the D-5 limitation |
| Reviewer cannot verify (no target/tool) | Owner or accountable maker | `NOT_TESTED` / `TOOL_UNAVAILABLE` with the exact missing check |
| Cross-domain DOMAIN_BLOCK tie | Ritsuka | Tie-break within controller scope; log rationale to Yuzuki (`18`) |
| Scope creep outside authorization | Owner | Hold; do not absorb silently |

## Admission to Stage 4

`PASS-to-Handler` requires, per `xyn-orchestrate.contract.md` §2:

- Valid AC from Yukari (`02`); each chain `PASS` with artifact refs and matching revisions.
- Stage 2 certificates present for the tier: Rinne QA, Sae (`15`) Security, Reika (`14`) Audit.
- `TIER_3_RELEASE` adds Kaname (`16`) release readiness.
- Yuzuki (`18`) ADR/ledger confirmation.
- Zero open `HARD_VETO` / `DOMAIN_BLOCK`.
- Evidence parity: verdicts reference the current artifact revisions; no stale pass.

If any condition is unmet → `BOUNCE [chain: reason]`. If only a business/priority/risk decision remains → `DECISION-REQUEST [options + tradeoffs]`. Admission is distinct from release authority; release stays with Kaname and the owner.