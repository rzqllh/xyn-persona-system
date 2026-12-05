# Dispatch, waves and execution modes

How to ship a wave that is bounded, traceable and honest about how it ran. Bounds come from `xyn-orchestrate.contract.md` §5 and `runtime.json` (`max_children: 3`, `max_child_depth: 2`).

## Wave sizing

| Constraint | Value | Enforced by |
|---|---|---|
| Leads per wave | 1 | Linter `WAVE-LEAD-COUNT` |
| Support per wave | ≤ 2 | Linter `WAVE-SUPPORT-COUNT`, `WAVE-TOO-MANY` |
| Distinct personas per wave | no duplicates | Linter `WAVE-DUPLICATE` |
| Delegation depth | ≤ 2 | Governance / runtime; assistants cannot delegate |
| Reviewers must not be wave members | enforced | Linter `CHECKER-IS-WAVE-MEMBER` |

Why one lead: a wave is a unit the owner can reason about and a join Ritsuka can reconcile cleanly. Two leads in one wave hide a dependency. If two domains are genuinely parallel, run two waves (or two lead-subgraphs serialized across waves), not one two-lead wave. Support specialists are independent scopes. An assistant is a support slot at depth 2 and is still a maker for anything it edits.

## Brief template (per worker)

```text
node:        <ID>
artifact:    <path> @ <revision>
scope:       read <paths>; write <paths>; tools <allowed>
focus:       <one problem domain, no full session history>
acceptance:  <criteria refs> — prove with <command/check> and report exit
return:      artifact+rev, checks run (cmd+exit+scope), verdict + diagnosis,
             risks/deviations, requested decisions
limits:      do not touch <other scopes>; do not review; do not delegate (assistant)
```

A brief that says "fix everything" or carries no acceptance is not a brief. Use `subagent-driven-development`'s implementer/task-reviewer prompt shape as reference text; use `dispatching-parallel-agents` for focused parallel briefs.

## Execution-mode decision

| Host capability | Mode | What to record |
|---|---|---|
| Verified native subagent / child-thread dispatch | `NATIVE` | child thread id + trace path |
| Real separate specialist profile run | `DIRECT_PROFILE` | profile id + session telemetry |
| No native dispatch; Ritsuka applies the method inline | `ASSISTED` | that no specialist ran; does not satisfy the gate |
| Unknown/blocked boundary | `NOT_VERIFIED` | the missing evidence |

`executing-plans` is the inline fallback: one context, a ledger of rulings, stop only on irreversible/destructive, security-sensitive, out-of-worktree side effects, or a plan so broken every path is a guess. In an XYN controller context, the "stop" set expands to owner-approval actions (see [verdicts-and-escalation.md](verdicts-and-escalation.md) §Escalation). Inline execution pauses and the ledger resumes it; it does not fabricate a subagent.

## Trace requirements for `NATIVE`

A `NATIVE` plan is valid only when each dispatched node carries:

- `execution.child_thread_id` — the runtime's child/thread id, non-empty.
- `execution.trace_path` — a path to the trace/log of that dispatch, non-empty.

Discover the host adapter before claiming any mode (`xyeena-orchestrate` §1). If none exists, `BLOCKED` / `ASSISTED`, never a printed simulated invocation.

## Serialize vs parallelize

| Parallel | Serial |
|---|---|
| Independent read-only investigations | Shared files / module |
| Isolated worktrees | One worktree, concurrent writers |
| Domains whose output doesn't feed another | Junction: one node's artifact is another's input |

## Honesty check before reporting

- Each node's mode matches how it actually ran.
- No `NATIVE` without a real trace.
- Maker ≠ checker; reviewer matches `get_reviewer_for`; PROVISIONAL routes surfaced.
- The wave did not exceed one lead + two support.