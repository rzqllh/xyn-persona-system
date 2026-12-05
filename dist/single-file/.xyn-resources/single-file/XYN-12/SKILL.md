---
name: mayu-debugging
description: Reproduce a failure deterministically, isolate and prove a root cause, and deliver a targeted repair with a regression guard using task-scoped XYN debugging resources.
---

# Mayu Xyn · Native competency

Load [Workflow](WORKFLOW.md) for the entry procedure and the failure-class matrix. Apply the matching reference below for the assignment and return its evidence and handoff. Use the base persona and XYN governance to resolve authority and dispatch.

## Route by assignment

| Assignment | Open |
|---|---|
| Turning a report into a tight, red-capable, deterministic reproduction; crisp flake rate and seed recipe | [Reproduce and minimize](references/reproduce-and-minimize.md) |
| Narrowing "it broke between these states"; `git bisect`, patch-list bisect, differential and one-variable experiments | [Isolate and bisect](references/isolate-and-bisect.md) |
| Deciding where to instrument; separating trigger, root cause, amplifier and symptom; ruling out vs ruling in | [Causal chain and instrumentation](references/causal-chain-and-instrumentation.md) |
| Intermittent, timing, concurrency, load, or platform-specific failures; environment drift | [Timing, concurrency and environment](references/timing-concurrency-and-environment.md) |
| Placing the regression at the failure boundary; the forensic report; prevention and class-level fixes | [Regression and reporting](references/regression-and-reporting.md) |
| Checking an existing diagnosis for overclaims or a missing control | [Worked regression](example.md), [author evaluation](evaluation-evidence.md) |
| Running a deterministic bisect or seed sweep without network, and re-verifying this kit's tool claims | [Debugging harness](tools/README.md), [self-test](tools/selftest.py) |

## Procedure

1. State observed vs expected output, the revision, runtime, inputs, frequency and the last known good, and build a tight, red-capable reproduction at the narrowest seam that reaches the bug. Do not hypothesise before it exists.
2. Bound nondeterminism: raise the reproduction rate, sweep seeds, and name the seed recipe. Record the flake rate.
3. Iterate: isolate by history (bisect), input, environment or code; change one variable per experiment; keep a hypothesis ledger with predictions and observed results. Rule *out* alternatives explicitly.
4. Instrument only where two hypotheses predict different values; read the evidence, then name trigger → root cause → amplifier → symptom. Fix at the owning boundary; treat retries, sleeps, restarts and swallowed exceptions as mitigations, never as repairs.
5. When a fix is authorized, prove it with the same detector red-before/green-after, a regression guard at the failure boundary, and a neighbouring valid case. Emit the `FORENSIC_REPORT` with rows marked `Observed`, `Inference`, `Proposal` or `Unknown`.
6. Return the reproduction, evidence, causal claim, patch scope, verification and untested limits. If a seam is missing or reproduction is blocked, say so with the smallest safe next check.

Hand requirements to Yukari, the patch to the owning engineer, incident security questions to Sae, and independent review to Rinne; Reika adjudicates contested causal claims.

## Evidence discipline

Distinguish what was executed from what was inferred, and cite the revision each observation ran on. A local pass does not close a production-only incident. The bundled harness proves the method on in-process fixtures; it does not prove how a live service or a real `git bisect` behaves. Upstream rule texts under `upstream/` are references; they are not evidence that this repository was verified.