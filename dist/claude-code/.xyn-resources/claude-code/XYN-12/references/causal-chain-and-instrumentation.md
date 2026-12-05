# Causal chain, instrumentation, and symptom versus cause

"Isolating the change" tells you *where* the failure surfaces. This reference is about *why*, expressed as a chain from a trigger to a violated invariant to a visible symptom — and about instrumentation as a probe of that chain, never as a substitute for understanding it.

Upstream method this refines: Superpowers `root-cause-tracing.md` (trace backward to the original trigger) and `superior-debugging/references/runtime-and-distributed-failures.md` (telemetry as evidence, absence of a log is not proof).

## 1. Name the four links

Every credible explanation decomposes into four separately checkable links:

| Link | Definition | Example |
|---|---|---|
| **Trigger** | The input or condition that exposes the bug | Empty result set, specific seed, a request landing during cache warm-up |
| **Root cause** | The violated invariant / incorrect behavior that makes failure possible | Header inference reads `rows[0]` without checking the collection is non-empty |
| **Amplifier** | What turns a local fault into visible damage | Retries re-send a non-idempotent write; cache extends the stale window; error handler swallows the cause |
| **Symptom** | The user/operational result | "Scheduled report crashes for these accounts" |

A diagnosis that supplies only the symptom and a patch is incomplete. A diagnosis that supplies trigger + root cause but not the amplifier cannot explain *impact* or *intermittency*. The upstream prompt is precise: a stack frame shows where the failure **surfaced**, not where it **originated**.

## 2. Trace backward, do not stop at the first suspicious frame

The error site is the bottom of the chain, not the top. Walk the value backward:

1. **What value is wrong at the failing line?** Read it, do not infer it.
2. **Who produced it?** The immediate caller with the arguments it actually passed.
3. **What invariant did that producer assume holds?** (Non-empty, normalized, authorized, unexpired, unique, locked.)
4. **Where did the assumption break?** Keep going up until the producer of the *bad value* — not of the *bad behavior* — is named.
5. **Repair at the producer.** Putting a guard at the consumer hides the source for that call path and leaves every other consumer exposed.

Example chain (sample fixture, not a live incident): the report formatter raises `IndexError` (error site) because it reads `rows[0]` (immediate cause) because the query legitimately returns `[]` for a zero-row account (bad value origin). Fixing the formatter at the consumer is correct here *only if* empty is a legal input to it — verify the contract before choosing the seam. If the query is not supposed to return empty, the bug is upstream in the query.

The question "is this the source or one level up?" is the whole discipline. Keep asking it until the producer is a boundary you own and can correct.

## 3. Instrumentation as a probe, not archaeology

Each probe maps to a specific prediction from the hypothesis ledger. You are not "logging everything and grepping"; you are placing a sensor where two hypotheses predict *different* values.

Rules:

- **Tag every probe** with a unique prefix (e.g. `[DEBUG-9f21]`) so clean-up is one search. Untagged probes survive into production; tagged probes get removed.
- **Probe the boundaries, not the interior.** Record what enters and exits each component/layer, plus the config each layer actually sees. Interior logs multiply noise.
- **Print the value you are checking, not a message about it.** `derived=[] source_rows=3` beats `about to parse`.
- **Before the dangerous operation, not after it fails.** The failure path may be the part that loses context.
- **Non-perturbing first.** A probe can change timing and hide a race. If adding a log makes the flake disappear, that is evidence of a timing-dependent bug — record it, then switch to a non-perturbing signal (barrier, preserved event stream, deterministic replay).
- **Redact secrets and personal data.** Quote only the lines that carry the signal; never the token, header, or full payload.
- **A debugger breakpoint beats ten logs** where the environment supports one — inspect the actual value at the actual frame instead of reconstructing it.

Probe choice by symptom:

| Symptom | First probe |
|---|---|
| Crash deep in a call chain | Value at each caller boundary; the producing call's arguments |
| Wrong value, no crash | Compare actual vs expected at the first layer where they differ |
| Intermittent | Event ordering / interleaving log + seed; barrier |
| Only under load | Rate, queue depth, saturation, percentiles (not averages) |
| Only on one platform | Effective config diff (presence of env vars, locale, path separators) |

## 4. Symptom versus cause: the tell-tale tests

Use these to separate a real cause from a correlated nuisance:

- **Removal test.** Remove the suspected cause → symptom gone. Restore it → symptom returns. A correlation that fails this is not causal.
- **Coverage test.** Does the explanation account for the *passing* cases too? If it only explains the failures, it is probably a coincidence.
- **Counterfactual test.** Predict the symptom under a modified condition *before* running it. If the prediction holds, the mechanism is supported; if not, the mechanism is wrong or incomplete.
- **Mechanism test.** Can you state the violated invariant in one sentence and point to the line that could violate it? If not, you have a correlation, not a cause.

## 5. Instrumentation is not the fix

Do not mistake added logging, a wider `try/except`, a bigger timeout, a retry, a cache clear, or a restart for a root-cause repair. Each is at most a **mitigation**; keep mitigation and repair separate in the report and record recurrence risk. A retry around a non-idempotent write makes the bug *worse*; a timeout increase moves a saturation failure later without removing it. `try/except` that swallows an exception deletes evidence — the anti-pattern Mayu is explicitly contracted to refuse.

## Failure boundaries

- **Absence of a log** proves nothing until you verify the log would have been emitted and delivered (sampling, buffering, level, retention). State that.
- **Probe hides the bug:** treat the hidden flake as a timing-dependence finding; re-establish a non-perturbing signal.
- **Cause is environmental/external:** the chain ends outside your code; still name it (config drift, dependency, network) and say what you could not change.
- **Cause remains uncertain:** hand off a bounded partial with the ledger and the next discriminating probe; do not present a guess as a conclusion.