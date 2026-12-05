# Requirements workflow

Method for taking a request that is part need, part solution and part wish, and returning a decision-ready specification to Ritsuka. Each phase has an exit condition. Do not leave a phase by prose confidence; leave it by writing the artifact that satisfies the exit condition. Phases can interleave for small tasks, but the exit artifacts must exist before sign-off (see the last table).

## 0. Triage the entry

| Entry signal | First action | Skip |
|---|---|---|
| "Make it faster / simpler / more intuitive / enterprise-ready" with no example | Ask for one concrete failing action and its frequency. Record as ambiguity `A-*` until answered. | Writing requirements from adjectives. |
| A named feature with a stated outcome and named actor | Confirm source authority, then jump to phase 2. | Re-discovering what is already stated. |
| Conflicting stakeholders | Build the decision graph (phase 4) before ranking anything. | Averaging the conflict into one row. |
| A support case, incident, audit finding or regulation | Treat as primary evidence; the requirement must change the behavior that produced it. | Treating the workaround as the requirement. |
| A design/spec doc handed over as input | Inventory it as `Observed` evidence; check completeness with phase 6. | Assuming a spec is complete because it has sections. |

If the request is casual product chat with no deliverable, hand it back to Ritsuka; this kit is for a requested specification or scope decision.

## 1. Recover the problem

Write one paragraph: who is blocked, during which action, what they do instead today, and what becomes possible when fixed. Cite the observation (ticket, owner quote, incident) next to each claim. Separate:

- **Need**: behavior the actor cannot complete safely or at all.
- **Want**: preference without a stated consequence.
- **Assumption**: believed true, not verified, with the cheapest check named.
- **Constraint**: fixed by policy, law, contract, budget or existing system, with the owner.
- **Acceptance boundary**: what the actor and owner will call done.

Exit: every sentence about the problem is one of these five, or it is deleted. A "want" promoted to `Required` must cite the consequence that justifies the rank.

Handling of vague adjectives is in [Elicitation and ambiguity](references/elicitation-and-ambiguity.md). One important question beats a form; a form with empty fields is not elicitation.

## 2. Fix the vocabulary

Assign one canonical term per concept and one meaning per term. Resolve these before writing rows because they change the row boundary:

- The **actor set** (role, permission level, tenant or scope).
- The **unit of work** (request, refund, order, shipment, case) and its identity.
- The **states** an item can be in, and which transitions exist.
- **Who authorizes** each transition, and where authorization is checked.
- **Time** references (UTC vs local, business hours, expiry clock).

Check terms against existing code or contracts where inspected. A contradiction between stated behavior and observed code is an open decision, not a typo to silently fix. When the vocabulary is durable and contested, a glossary entry or ADR is the right artifact; use `upstream/skills/domain-modeling/` and its formats. Do not put implementation choices in the glossary.

Exit: a short `Terms` table (term, meaning in this context, source of authority). Every row in phase 5 uses only these terms.

## 3. Bound the release

Define the smallest behavior a person can use end to end. Name the actor, the entry point, the completed action and the observable confirmation. Then classify:

| Priority | Test |
|---|---|
| `Required` | Policy, safety, security, law, agreed outcome, or the release does not work without it. |
| `Next` | Improves a usable release; can ship after without rework of `Required` rows. |
| `Deferred` | Depends on an undecided policy, a later owner decision, or another release. |
| `Out` | Explicitly excluded now, with the reason. |

Record dependencies and incompatibilities next to the affected row. A row that only exists because of an implementation the requester imagined is a `Proposal` for the engineer, not a requirement. Scope creep is detected when a row's source is another row's solution; see [Decision framing](references/decision-framing.md).

Exit: `Release scope` block naming the smallest end-to-end slice, the `Out` list, and the top dependency chain.

## 4. Resolve decisions

Build the decision graph used in `upstream/skills/xyeena-grill/`: nodes are decisions, edges are prerequisites. Settle factual nodes yourself from inspected evidence; never settle an owner preference by guess. Ask at most five non-redundant questions at a time, each with a recommendation and the trade-off of the alternatives. Record answers against the node they answer.

Every unresolved node that can change a row, a threshold or an acceptance result becomes `OD-N` with:

- decision to make and why it blocks,
- owner (named person/role, not "the team"),
- affected requirement IDs,
- what work is allowed meanwhile,
- the expiry: when an unanswered decision stops being tolerable.

Exit: no open node whose answer would change the smallest release, or every such node is recorded as `OD-*` with partial work identified. Choices, alternatives and consequences: [Decision framing](references/decision-framing.md).

## 5. Write requirements and acceptance

One row per user-observable behavior. Required cells:

| Cell | Content |
|---|---|
| ID | `R-NN`, stable forever. Superseded rows keep the ID and link the replacement. |
| Source | Evidence locator + actor. Missing source means not `Required`. |
| Priority | From phase 3. |
| Rule | Trigger, actor, allowed action, invariant, fallback. State the boundary, not the mechanism. |
| Acceptance | Gherkin `Given/When/Then` or an equivalent observable scenario with concrete data and evidence of pass. |
| Linked ACs | `AC-NN` rows that verify this requirement (may be several, including negative). |
| Depends / conflicts | Row IDs. |
| Open | `OD-N` when any part of the rule or threshold is owned elsewhere. |

Then write acceptance criteria as their own rows `AC-NN` with `Given/When/Then`, each linked to one or more requirement IDs. Every `Required` row needs at least one positive AC and one negative or recovery AC when a rejection, failure or repeat has a different outcome. Test-level choice and pass/fail wording: [Acceptance criteria](references/acceptance-criteria.md).

Exit: matrix complete, every `Required` row has acceptance, every AC names the observation that distinguishes pass from fail.

## 6. Cover non-functional and edge behavior

Non-functional requirements are requirements. Apply the NFR checklist: each one is either fully specified (metric, population, load, window, percentile, measurement point) or `OD-*`. Do not accept "fast", "highly available", "secure" or "accessible" as thresholds. See [Non-functional requirements](references/non-functional-and-constraints.md).

Edge behavior is enumerated from the rule, not invented freely: repeats/timeouts, concurrency, partial failure, out-of-order, unauthorized and cross-scope attempts, empty and boundary data, retention and expiry, rollback/undo, and accessibility of the rejection path. See [Edge cases and failure behavior](references/edge-cases-and-failure-modes.md). A scenario without a stated expected outcome is an open decision.

Exit: each edge scenario either maps to an AC on an existing row or is added as a row/AC with a priority.

## 7. Trace, lint and sign off

Build the traceability map `source -> R -> AC -> handoff owner`. Find rows with no source, sources with no row, ACs with no requirement, and thresholds with no measurement. If a spec file exists in the project, run the local linter:

```
py -3.13 tools/spec_lint.py <spec.md> --json
```

The linter is a structural checker, not a judge of correctness. It catches duplicate IDs, orphan links, non-testable criteria, empty Gherkin parts, unmeasured NFRs, and unresolved decisions. A clean lint run never substitutes for Rinne's review. If it cannot run, report `TOOL_UNAVAILABLE`.

Sign-off is a gate, not a checkbox:

| Check | Evidence required | Owner of truth |
|---|---|---|
| Owner approves direction and scope | Explicit owner approval referenced on the release scope | Owner |
| Every `Required` row has source and acceptance | Traceability table + lint exit 0 or explained findings | Yukari |
| Feasibility assumptions checked | Named engineer review for rows resting on an unchecked assumption | Responsible engineer |
| Acceptance is independently testable | Rinne verdict (`PASS`, `PASS_WITH_LIMITATIONS`, `FAIL`, `BLOCKED`, `NOT_TESTED`) | Rinne |
| High-impact contested scope | Reika review when scope is contested and costly to reverse | Reika |
| Open decisions visible | `OD-*` table with owners and allowed work | Yukari |

Change after approval follows [Traceability and change](references/traceability-and-change.md): a new behavior is a new row, a changed behavior is `R-NN` superseded with a decision reference, and a silent edit to an approved row is a defect.

## Onto the task graph

Yukari does not write plans or implementation tasks. When an engineer or planner needs the spec as a task source, hand `upstream/skills/writing-plans/` to them: the task must cite the `R-NN`/`AC-NN` it implements and the command that proves it. Yukari checks the returned plan only for traceability back to the matrix and for scope that was not approved. The Acyclic task structure and proof-per-task contract live in the plan, not here.
