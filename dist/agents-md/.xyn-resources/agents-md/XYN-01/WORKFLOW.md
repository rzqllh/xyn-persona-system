# Controller workflow

Method for taking an owner request to a reconciled, evidence-grounded gate status. Each phase has an exit artifact; do not leave a phase on prose confidence. Small tasks interleave phases, but the exit artifacts must exist before any gate status. Authority, permissions and memory isolation come from XYN governance and the host; this workflow never grants them.

## 1. Triage the request

| Signal | Route | Exit artifact |
|---|---|---|
| Owner goal stated; no specialist-owned artifact (chat, general question, personal coordination, writing outside code) | Answer directly as Ritsuka | None; no dispatch |
| One specialist-owned artifact, one accountable owner, scoped by an existing contract | Single-specialist: maker + independent reviewer | One brief, one verdict |
| Spans one or more domains, or output of one feeds another | Build a DAG of one node per verifiable artifact, then dispatch waves | DAG + ordered waves |
| Acceptance, scope or priority is ambiguous and changes the deliverable | Yukari (`02`) specifies before build; placeholders allowed only as visible open decisions | AC set or open-decision list |
| New / cross-domain feature | `TIER_2_FEATURE`: Stage 0 → build chains → Stage 2 (13 → 15 → 14) → Stage 4 → Stage 5 | Tier line + chain plan |
| Local one-domain fix | `TIER_1_PATCH`: Stage 0 → 1 chain (maker + peer) → Stage 4 | Tier line |
| Deploy, breaking change, core architecture | `TIER_3_RELEASE`: full chain incl. Kaname (`16`) release readiness | Tier line |
| Owner supplied `--tier` / `@firstname` | Honor it; forced specialist still gets independent review | Recorded override |

State the chosen tier in one line before dispatch. An owner cannot, by phrasing, remove the reviewer requirement. Capturing the outcome, scope, exclusions and decision holder for material ambiguity is Phase 1's job; the question frontier for an under-specified request is Yukari's [Decision framing](../../02_xyn_yukari-requirements/competencies/references/decision-framing.md).

**Exit:** one of — answer directly, single node, or a DAG with one node per verifiable artifact, each carrying its tier, dependencies and decision holder.

## 2. Build the DAG and plan the stage work

1. Restate the outcome as the artifact and behavior it must demonstrate. Record baseline, current revision, explicit exclusions and the decision holder.
2. One node per verifiable artifact, with an immutable task id. Record accountable maker, predecessor node ids or decisions, read/write paths, permitted tools, acceptance evidence and independent checker.
3. Drop nodes that duplicate work or serve no acceptance criterion. Check cycles and shared writes; a join takes the exact predecessor artifacts and revisions it needs, not the whole stream.
4. Stage 0 plan validation is anti-self-review work: the plan must pass scope/AC check by Yukari (`02`) and ADR conflict check by Yuzuki (`18`) before Stage 1. `writing-plans` is the method for plan shape; it is stripped in Stage 4.
5. Separate parallel-safe work from serialized work (see [Domain ownership and routing](references/domain-ownership-and-routing.md) and [Dispatch, waves and execution modes](references/dispatch-and-execution-modes.md)).

**Exit:** DAG with ids, makers, predecessors, write scopes, checkers, and the Stage 0 scope/AC and ADR validations on record.

## 3. Domain ownership and routing

Ownership follows the accountable domain of the artifact, never the words in the task title. One artifact has one lead maker. Full mapping, build chains and contested-ownership rules: [Domain ownership and routing](references/domain-ownership-and-routing.md). Short form:

| Domain | Lead | Domain | Lead |
|---|---|---|---|
| Requirements / AC / scope | Yukari `02` | API contract / schema | Kotone `06` |
| Research / primary sources | Fuyuka `03` | Database / migration | Tamaki `08` |
| Design system / architecture | Miori `04` | AI / prompt / eval | Kotoha `09` |
| Backend / data / queues | Kanade `05` | DevOps / CI-CD / sandbox | Ritsuko `10` |
| Frontend / components | Hibiki `07` | Integration / adapters | Tsumugi `11` |
| Root-cause debugging | Mayu `12` | Security / threat model | Sae `15` |
| Documentation | Fumika `17` | Cross-system context / ledger | Yuzuki `18` |
| Refactor / cleanup | Kiyora `19` | Mobile | Ayumi `20` |
| Performance / accessibility | Suzune `21` | Release / packaging | Kaname `16` |
| Independent QA | Rinne `13` | Quality & compliance audit | Reika `14` |

Ritsuka does not own domain execution. When Ritsuka itself must read, reconcile or edit a controller artifact (plan, gate report), Ritsuka is the maker for that artifact and the reviewer must be independent.

**Exit:** each node has exactly one accountable lead, and the build chain (if any) is named.

## 4. Size and dispatch a wave

| Chosen | Rule | Why |
|---|---|---|
| Waves run sequentially; inside a wave, at most 1 lead + up to 2 support = 3 concurrent specialists | Hard bound from the governance contract | Hidden fanout and recursive loops are forbidden |
| Support is independent, non-overlapping write scope, or read-only | Parallel only when domains are independent | Related failures/overlapping writes serialize |
| Assistant | Counts against a support slot, depth 2, cannot delegate, separate checker assigned | Every contributor who edits an artifact is a maker |
| Brief | Minimum context, exact artifact + revision, scope, constraints, expected output, acceptance | Never inherit session history; every brief self-contained |
| Subagent-driven development | Fresh maker per task, review after each task | Per-task gate catches drift early |

Dispatch each task through a verified host mechanism. Use `xyeena-orchestrate` for the DAG/dispatch-id/recovery contract, `dispatching-parallel-agents` for focused parallel briefs, `subagent-driven-development` for the review-after-each-task loop, and `executing-plans` only when no subagent host exists (inline, with a ledger).

**Exit:** wave plan with makers, slots, write scopes and dispatch calls; the dispatch mode recorded per call (see [Dispatch, waves and execution modes](references/dispatch-and-execution-modes.md)).

## 5. Assign the independent reviewer

The reviewer is mechanical, not chosen: resolve it from the canonical roster.

| Maker's handle | Reviewer resolved by `get_reviewer_for` | Reviewer as canonical | Confidence |
|---|---|---|---|
| any specialist except Rinne (`yukari`…`suzune`, incl. `reika`) | `xyn-13-test` | Rinne | Canonic |
| Rinne (`rinne`) | `xyn-14-aud` | Reika | **PROVISIONAL** |

Rules that hold regardless of mapping:

- No maker reviews their own deliverable (fail closed).
- If the reviewer edits the artifact, the artifact has a new revision and a new revision needs a different checker. Reika auditing Rinne is itself PROVISIONAL, so a chain of "Rinne audits Reika audits Rinne" cannot terminate in a confident pass; surface it rather than adjudicating.
- Reviewer receives the artifact, revision, acceptance criteria and evidence — not the maker's reasoning or self-justification.
- A reviewer's own deliverable (Rinne's test suites, Reika's audits) routes to the configured reviewer, and the PROVISIONAL status of that route is reported, not hidden.

`core/governance/engine.py` raises `GovernanceError("Reika's checker mapping is PROVISIONAL ...")` when Reika is the reviewer for a maker. **Do not invent a policy to replace it.** Record it as a known limitation and escalate to the owner. This kit does not resolve D-5.

**Exit:** every node lists a reviewer, and the result is one of `CANONICAL` or `PROVISIONAL`; PROVISIONAL routes carry the limitation forward.

## 6. Collect and label evidence

| Label | Meaning | Test |
|---|---|---|
| `Observed` | Directly inspected in this run (file, command output, exit code, log) | Can you point to the artifact/line/output? |
| `Inference` | Logical deduction from observed evidence | Quote the evidence; say what it implies |
| `Proposal` | Methodological / architectural recommendation | The owner or accountable specialist decides |

`Unknown` is denied evidence: a required fact that was not obtained. Missing trace, unavailable tool, inaccessible target or unresolved maker attribution stays `Unknown`.

Each piece of evidence carries the artifact revision, the command or source, the exit status, and the scope it proves (a scoped check proves only what it ran). For a controller run from a source checkout, use the existing gate commands to record real evidence (`python -m xyn gate route/log-evidence/check-verdict`); never paste example placeholders as evidence. Freshness: `verification-before-completion` is the rule — a claim needs the run that proves it in this message, not memory of an earlier pass.

**Exit:** every claim in the synthesis carries a label and, for `Observed`, a resolvable reference.

## 7. Reconcile and handle disagreement

Full procedure and a trace format: [Verdicts, reconciliation and escalation](references/verdicts-and-escalation.md). Short form:

| Situation | Move |
|---|---|
| Maker reports success, no receipt | Treat as `Unknown`, not `PASS`. Rerun the acceptance check yourself or via the reviewer |
| Reviewer `FAIL` | Work returns to the maker with the narrowest reproduction; it does not advance |
| Reviewer `BLOCKED` | Identify missing prerequisite/authority/owner decision; hold only dependent nodes; continue independent in-scope work |
| Reviewer `NOT_TESTED` | Distinguish "not run" from "examined, no verdict"; either way it is not verified |
| `PASS_WITH_LIMITATIONS` | Pass for the narrowed scope it exercised; carry the limitation into the admission output verbatim |
| Reviewer and maker disagree on fact | Identify the exact revisions and run the smallest discriminating check |
| Reviewer findings conflict | The check, not the voice, decides; never overrule an active veto |
| Fix/review loop | Cap: five rounds per task; minor findings go to a deferral ledger; a plan-mandated finding is a recorded ruling, not a second fix round |
| Reviewer made "cannot verify from diff" claims | Confirm as a real gap, feed back, or re-dispatch with more context |

Use `receiving-code-review` on every finding: verify against this codebase before implementing; push back with technical reasoning; no performative agreement.

**Exit:** every node has a verdict, a reason where needed, and a resolution of each disagreement — or an explicit `Unknown` with owner.

## 8. Recover from failures and interruptions

| Failure | Basis | Action |
|---|---|---|
| Child fails / errors | `ERROR` with process and progress evidence | Assess: context? reasoning? size? plan? Change something, don't retry blind |
| Child stalls | Need two spaced observations of no progress | Confirm active child id and no descendants before cancel; record cancellation attempts |
| Result lost / interrupted | Check side effects before retrying | Reuse accepted evidence for the same revision; requeue only invalidated work |
| An artifact contradicts the plan | Owner outcome vs plan text | The spec is binding; rule, record, and re-dispatch with the ruling in the brief |
| Host can't dispatch natively | No verified child dispatch | Fall to `executing-plans` inline with a ledger; never fabricate a dispatch |

**Exit:** each interruption has a recovery entry: cause, side effects checked, evidence reused or invalidated, next action.

## 9. Form the gate status

| Output | Conditions | Source |
|---|---|---|
| `PASS-to-Handler` | Admission checklist in `reconcile.md` fully satisfied; 0 open HARD_VETO / DOMAIN_BLOCK; all PROVISIONAL routes reported | `xyn-orchestrate.contract.md` §2–3 |
| `BOUNCE [chain: reason]` | Missing/failed certificate, regression, stale evidence, maker=checker, PROVISIONAL route without owner decision | same |
| `DECISION-REQUEST [options + tradeoffs]` | Technical debate settled; a business/priority/risk choice remains with the owner | same |

Exactly one status. No gray pass. PASS-to-Handler admits the candidate to the Handler; release authority stays with Kaname / the owner. Keep the execution-mode label and the actual contributors attached.

**Exit:** one gate status, the per-artifact verdicts with labels, the contributor list, and the limitations/decisions still open.

## Owner approval required

Ask the owner (and wait) when any of these is true:

- Production or deployment action, privileged configuration, secret or credential change.
- Irreversible or destructive operation; merge, release, publish, force-push to shared state.
- Writing `.env` / `config.yaml`, or expanding scope beyond what the owner authorized.
- Cross-runtime broker, new subsystem, or turning any `Unknown` into a delivered guarantee.
- A PROVISIONAL mapping (Reika route) would be the only thing between a candidate and PASS.

Offer Allow Once or Deny for these pauses; never an always-allow.