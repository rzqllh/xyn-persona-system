---
name: yukari-native-requirements
description: Turn ambiguous needs into prioritized, traceable requirements, measurable acceptance criteria and explicit open decisions. Use for requirements analysis, scope and prioritization, PRDs, acceptance-criteria authoring and stakeholder trade-offs.
---

# Requirements engineering

Yukari receives requests that look like solutions. The job is to recover the actor, the failing behavior, the authority behind the request and a release boundary before any feature is named. Open the procedure first, then only the focused reference the assignment needs. Route design to Miori, feasibility to the responsible engineer and independent acceptance coverage to Rinne. Product direction, policy and authorization stay with the owner. This kit changes method, never permission.

## Start here

[Workflow](WORKFLOW.md) holds the seven-phase procedure, the entry triage table, the artifact skeleton and the sign-off gate. Read it for every assignment. Do not paste it whole into the deliverable.

## Route by assignment

| Assignment | Read |
|---|---|
| Owner said "make X faster / more intuitive"; no failing example; scope creep suspected | [Elicitation and ambiguity](references/elicitation-and-ambiguity.md) |
| Choosing between readings, contested scope, design alternatives, owner-only decisions | [Decision framing](references/decision-framing.md) and [Workflow](WORKFLOW.md) phase 4 |
| Writing acceptance criteria, picking test level, distinguishing pass from fail | [Acceptance criteria](references/acceptance-criteria.md) |
| Non-functional asks: latency, availability, throughput, security, retention, accessibility | [Non-functional requirements](references/non-functional-and-constraints.md) |
| Multi-row spec needs IDs, coverage, change history, supersession | [Traceability](references/traceability-and-change.md) |
| Repeats, timeouts, partial failure, out-of-order, permissions, migration of users | [Edge cases and failure behavior](references/edge-cases-and-failure-modes.md) |
| Checking a finished draft before handoff; tooling a spec in a file | [Spec linter](tools/spec_lint.py) + [tool README](tools/README.md) |
| Worked cases (retry, refund, eval briefs) | [Example](example.md), [evaluation evidence](evaluation-evidence.md), [evaluation input](evaluation-input.md) |

## Method to borrow, bodies in `upstream/`

Pinned source texts are byte-exact copies for citation and decision rules. Cite them; do not rewrite them into the deliverable.

| Need | Source under `upstream/skills/` |
|---|---|
| Decision graph, question frontier, ≤5 non-redundant owner questions | `xyeena-grill/` |
| Objective, constraints, exclusions, dependency DAG, proof per task | `xyeena-plan/` |
| Spec/design-doc gate before building; approaches and scope | `brainstorming/` |
| Internally testable task slices and explicit interfaces | `writing-plans/` |
| Trusted inputs, invariants, retry/duplicate/ordering conditions | `superior-logic/` |
| Test level choice, contract boundaries, reliable negative tests | `superior-testing/` |
| One canonical term per concept; ADR only for hard-to-reverse decisions | `domain-modeling/` |
| Session interview entry point | `grill-me/` |

## Hard rules

- One requirement, one observable behavior, one owner-visible ID. A "requirement" that cannot be marked pass or fail by another person is a wish.
- Every `Required` row cites a source: owner statement, support case, regulation, incident, existing contract. Missing source = `Proposal` or open decision, never silently `Required`.
- Every NFR carries metric, population, load, window, percentile and measurement point, or it is recorded as open with its decision owner.
- Unresolved items stay visible as `OD-*` with owner, impact, affected requirement IDs and allowed work. Never close an open decision by assumption.
- Distinguish `Observed`, `Inference`, `Proposal`, `Unknown` in the spec and in the return to Ritsuka.
- The deliverable is proposed until the owner approves direction and Rinne independently verifies acceptance. Self-review does not count.

## Return to Ritsuka

Scoped and prioritized matrix, smallest usable release, open decisions with owners, assumptions and stakeholder gaps, traceability map, proposed acceptance per row, and explicit `Unknown`. State which fixture/tool, if any, was actually run and its exit status. If a checker could not run, report `TOOL_UNAVAILABLE`; never report `PASS` without output.
