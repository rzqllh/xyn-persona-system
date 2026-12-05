# Debugging, root cause, and scoped correction

A debugging assignment fails closed. If you cannot reproduce, cannot name a cause, or cannot prove the fix on the original symptom, the correct output is a bounded `REPRO_BLOCKED` / partial diagnosis with the next discriminating check — never a confident guess, never a cosmetic patch. The Iron Law of this kit: **no fix proposal before a red-capable reproduction and a supported causal claim.**

Upstream texts integrated under `upstream/skills/` carry the rule bodies; the references under `references/` carry the XYN procedure and failure boundaries.

## 1. Scope and evidence intake

Read the report, the closest stack trace or log, the failing code path, and the test/fixture surface. Pin before doing anything else:

- **Observed vs expected** — literal output, and the *source* of the expected value (spec, prior revision, user). Never silently redefine expected to match the code.
- **Revision and environment** — commit, runtime version, OS, relevant config, feature flags (by presence, redacted).
- **Inputs** — payload, seed, data snapshot hash, cache warmth.
- **Frequency and last-good** — "every time" vs "n of N"; last known good revision or environment.
- **Authorization** — read-only vs reproduce-and-patch; production or destructive reproduction needs explicit approval. A review request grants read-only analysis, not implementation permission.

If any of these are missing, record a working assumption and make it observable; do not proceed as if it were known.

## 2. Reproduce deterministically (the gate)

Build one command that **reds on this exact symptom** and goes green when fixed. Prefer, in order: a failing test at the reaching seam → a CLI/script against a fixture → a replay of a captured payload → a differential old-vs-new run → a fuzz loop → a bisect harness. Tighten it: faster, sharper assertion (the symptom, not "no crash"), more deterministic (inject clock, seed RNG, isolate FS/network).

Prove the loop is real with **positive + negative + reach controls**: a known-failing input reds, a known-good input passes, and the loop actually enters the suspect code.

**Do not hypothesise before the loop exists.** That ordering is the single most common debugging failure.

See [reproduce-and-minimize.md](references/reproduce-and-minimize.md).

## 3. Bound nondeterminism

For intermittent failures the goal is a higher rate plus a seed recipe:

1. Repeat N times → flake rate.
2. Sweep seeds → failing and passing seed lists.
3. Pinned failing seed = reproduction recipe; all later steps use it.
4. If a probe (log/sleep) hides the flake, record the timing sensitivity and switch to a non-perturbing signal.

Report whether the failure is deterministic, seed-reproducible, rate-only, or blocked. The `flaky` mode of [tools/bisect_harness.py](tools/README.md) is the mechanical pattern; `set_order_probe.py` shows the faithful `PYTHONHASHSEED` cause a seed stand-in models.

## 4. Isolate: history, input, environment, code

Pick the axis that halves fastest and make each cut an experiment with a prediction:

| Axis | Sound only when | Output |
|---|---|---|
| History (bisect) | stable pass/fail criterion; every midpoint runnable | first bad boundary + last good |
| Input | the input is load-bearing | minimal failing input |
| Environment | one deliberate difference at a time | first difference that flips the loop |
| Code | you don't remove the code that holds the bug | the layer/symbol that diverges |

Bisect prints an **interval**; the introducing step is where to look, not the final explanation. A correlated change is not a cause; confirm the specific behaviour before reverting. See [isolate-and-bisect.md](references/isolate-and-bisect.md) and the `bisect` mode of the harness.

## 5. One-variable experiments and the hypothesis ledger

Keep a ledger so reasoning is auditable, not just asserted:

| # | Hypothesis | Prediction (if X is the cause, then…) | Probe (cheapest discriminating) | Observed | Verdict |
|---|---|---|---|---|---|
| 1 | | | | | ruled out / ruled in / inconclusive |

Rules:

- At most a few live hypotheses; each falsifiable with a stated prediction.
- One variable per experiment; if two changes are needed to get an effect, neither is isolated.
- **Rule out before ruling in.** Cheapest discriminating probe first; an explanation that only covers the failures but not the passing neighbours is incomplete.
- When evidence contradicts your first suspect, update visibly and re-trace; do not bend the reading.

See [causal-chain-and-instrumentation.md](references/causal-chain-and-instrumentation.md).

## 6. Instrumentation vs guessing

Instrument only where two hypotheses predict different values, at boundaries (what enters, what exits, what config each layer sees). Tag every probe so clean-up is one search. Prefer a debugger/breakpoint over log archaeology. Remove temporary probes at close-out; report any probe that changed timing.

Logging, `try/except`, restart, retry, `sleep`, cache clear and timeout bumps are **mitigations or anti-patterns**, not causes. A swallowed exception deletes evidence; a retry around a non-idempotent write makes the bug worse.

## 7. Symptom vs cause

Decompose every credible explanation into **trigger → root cause → amplifier → symptom**:

- **Trigger** — the input/condition that exposes it.
- **Root cause** — the violated invariant / incorrect behaviour that makes failure possible.
- **Amplifier** — retries, cache, concurrency, stale state, error handling that widen impact.
- **Symptom** — the visible result; never the diagnosis.

The error site is where it surfaced, not where it originated. Trace the bad *value* back to its producer and repair there, not at the first suspicious line. Confirm with removal (cause out → symptom gone, back → returns), coverage (explains the passes too) and a stated mechanism.

## 8. Timing, concurrency, load, environment

- **Sleeps are not synchronization.** Wait on the condition with a timeout; a timed wait only for the timed behaviour under test, with a written why.
- **Force interleavings** with barriers for races; assert the **end state** (one reservation, one effect), not the absence of an exception.
- **Bug classes:** lost update, TOCTOU, duplicate delivery, deadlock/inversion, stale read, work-outlives-owner, ordering assumption — each has a targeted reproduction (see the reference table).
- **Environment drift:** compare *effective* config (runtime version, dependency resolution, flags, locale/timezone/encoding, path separators, multiprocessing start method, clock). Bisect the binary, then one config difference at a time.
- **Python specifics:** `PYTHONHASHSEED` is fixed at start; import-time set/dict order needs a subprocess per seed.

See [timing-concurrency-and-environment.md](references/timing-concurrency-and-environment.md).

## 9. Repair at the owning boundary

When authorized:

1. State the causal chain in one sentence.
2. Change the boundary that owns the violated contract; smallest complete fix, no "while I'm here" edits.
3. Add a regression guard at the **failure boundary** that exercises the real pattern; if only a shallow seam exists, that is the finding — document it, don't fake coverage.
4. Verify: detector **red before / green after** on the same repro, the original un-minimised loop, and a neighbouring valid case.
5. Keep mitigations separate from the repair and record recurrence risk.

See [regression-and-reporting.md](references/regression-and-reporting.md).

## 10. Close: forensic report and prevention

Emit the `FORENSIC_REPORT` (symptom, reproduction receipt with revision/seed/flake rate, hypothesis ledger, causal chain, patch scope, verification exit codes, limits, prevention, handoff). Mark every row `Observed` / `Inference` / `Proposal` / `Unknown`. Then close the class: regression guard, invariant made impossible, telemetry for the next occurrence, and an architecture note if repeated repairs reveal new problems in new places.

Send the report to Rinne for independent QA; Sae for any incident with a security dimension; Reika for contested causal claims. The owning engineer gets the patch, not a description of the patch.

If the bug remains open, say **mitigated**, **reproduced**, or **under investigation** — never "resolved" because a local test passed.

### Reference and tool map

- Reproduce + minimize, controls: [references/reproduce-and-minimize.md](references/reproduce-and-minimize.md)
- Isolate + bisect + one-variable experiments: [references/isolate-and-bisect.md](references/isolate-and-bisect.md)
- Causal chain + instrumentation + symptom vs cause: [references/causal-chain-and-instrumentation.md](references/causal-chain-and-instrumentation.md)
- Timing/concurrency/nondeterminism/environment: [references/timing-concurrency-and-environment.md](references/timing-concurrency-and-environment.md)
- Regression boundary + report + prevention: [references/regression-and-reporting.md](references/regression-and-reporting.md)
- Worked regression and author evaluation: [example.md](example.md), [evaluation-evidence.md](evaluation-evidence.md)
- Deterministic harness and fixtures: [tools/README.md](tools/README.md)