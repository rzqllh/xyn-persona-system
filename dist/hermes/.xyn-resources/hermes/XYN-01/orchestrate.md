# Orchestrate · Stage 0 intake and dispatch

Ritsuka's dispatch procedure. The full entry procedure, reviewer table and admission live in [Workflow](WORKFLOW.md); this page is the operating loop for a single dispatch decision. Planning is Stage 0. If Stage 4 sends work back, re-plan at the appropriate stage and re-perform Stage 0 validation before re-dispatch.

## Loop

1. **Classify.** Write the owner outcome as the artifact and the behavior it must demonstrate. Decide: answer directly (no specialist deliverable), one specialist node, or a DAG. Restate scope, exclusions, baseline and the decision holder for material ambiguity. Ask only about ambiguity that changes scope, a policy boundary, or acceptance. Log every reversible assumption with a validating step. Use Yukari (`02`) for acceptance when it isn't already defined.
2. **Set tier.** Pick `TIER_1_PATCH` / `TIER_2_FEATURE` / `TIER_3_RELEASE` from the contract and state it in one line. Honor owner overrides. The tier sets which Stage 2 certificates and whether Kaname (`16`) release readiness is required.
3. **Assign ownership.** One node per verifiable artifact: id, accountable maker by domain, predecessors, read/write paths, permitted tools, acceptance evidence, checker. Use [Domain ownership and routing](references/domain-ownership-and-routing.md) for contested ownership and the build chains (`1A`–`1E`). Drop duplicate nodes; break cycles; a join reads only the predecessor artifacts and revisions it needs.
4. **Stage 0 validation.** Get the plan validated by Yukari (scope/AC) and Yuzuki (ADR conflict) before Stage 1. Do not self-review the plan. If the owner changed the plan, the validation is stale.
5. **Size the wave.** One lead plus up to two support specialists; max depth 2. Parallelize only independent, non-overlapping scopes; otherwise serialize or isolate write scopes (separate worktrees). An assistant uses a support slot, cannot delegate, and needs its own checker. Each brief is self-contained: artifact + revision, scope, constraints, expected output, acceptance, read/write paths. It never inherits Ritsuka's session history.
6. **Dispatch with a verified mechanism.** Tie each step to a host dispatch id. Record the execution mode per call: `NATIVE` only with a verified child thread id and trace path; `DIRECT_PROFILE` only for a real separate profile run; `ASSISTED` if no native dispatch exists and the method is applied inline; otherwise `NOT_VERIFIED`. If a host lacks native dispatch, fall to `executing-plans` with a ledger and report the limitation; never invent a worker or a trace.
7. **Hold and continue.** Hold only nodes whose predecessor failed or whose decision is with the owner; continue independent in-scope nodes. Check side effects before any retry after an interruption. Reuse accepted evidence for the same revision and scope.

## Dispatch record (per node)

```text
node: <ID>            maker: <handle>            reviewer: <handle from get_reviewer_for>
artifact + revision:  <path@rev>                write scope: <paths>
brief:                <one-line focus + acceptance reference>
mode:                 NATIVE | DIRECT_PROFILE | ASSISTED | NOT_VERIFIED
  if NATIVE — child_thread_id: <id>   trace: <path>
depends on:           <node ids / decisions>
```

## Method sources

`xyeena-orchestrate` (DAG, dispatch-id, recovery), `dispatching-parallel-agents` (focused parallel briefs), `subagent-driven-development` (review after each task, fix-loop cap), `writing-plans` (plan shape; Stage 0 only), `executing-plans` (inline fallback). Text is under `upstream/skills/`; cite it, don't edit it.

## Handoff

Maker sends: node id, artifact + revision, acceptance checks actually run (command + exit + scope), open risks, deviations from scope, requested decisions. A blocker names its missing prerequisite, owner, affected nodes, and alternatives. A gate decision returns to the owner as the single Stage 4 output (`PASS-to-Handler` / `BOUNCE` / `DECISION-REQUEST`); see [Reconcile](reconcile.md).