# Reproduce deterministically and minimize

A bug you cannot trigger on demand is a rumor, not a diagnosis. The first deliverable of a debugging assignment is one command that goes red on this specific symptom and green once it is gone. Everything later — bisection, hypothesis tests, instrumentation — consumes that command. No command, no hypothesis.

Upstream method this refines: Superpowers `systematic-debugging` Phase 1 and Matt Pocock `diagnosing-bugs` Phase 1 both put the feedback loop before any reading of code. Section refs: [systematic-debugging/SKILL.md](../upstream/skills/systematic-debugging/SKILL.md), [diagnosing-bugs/SKILL.md](../upstream/skills/diagnosing-bugs/SKILL.md).

## 1. Pin the symptom before touching anything

Record, in writing, before you form a theory:

| Field | What to capture | Why it matters later |
|---|---|---|
| Observed output | Exact error string, wrong value, exit code, wrong timing | The regression guard asserts this literal, not "didn't crash" |
| Expected output and its source | Spec clause, prior version behavior, user statement | Distinguishes defect from misunderstood contract |
| Revision | `git rev-parse HEAD`, dependency lock hash | Evidence only covers the tree it ran on |
| Runtime and OS | interpreter/runtime version, libc, timezone, locale | Multiprocessing defaults, sort stability, and path parsing all vary by platform |
| Inputs / data state | seed, payload, DB snapshot hash, cache warmth | A repro without its input is not a repro |
| Frequency | "every time", "n of N", "only under load" | Sets the loop target: deterministic vs higher-rate |
| Last known good | commit, version, or environment | The left end of any bisect |

Do not silently redefine "expected" to match what the code does. If the contract is ambiguous, name the ambiguity and route it to the owning engineer (Yukari for acceptance criteria, Kotone for API semantics); do not bake your guess into a test.

## 2. Build a tight loop

Order of preference, cheapest and sharpest first:

1. A failing unit/integration test at the seam that actually reaches the bug path.
2. A CLI or script invocation on a fixture input, diffing output against a known-good snapshot.
3. A replay of a captured payload, log slice, or event stream through the code path in isolation.
4. A differential run: same input through old revision vs new revision, or two configurations, and diff the two outputs.
5. A property/fuzz loop when the symptom is "sometimes wrong output".
6. A bisection harness (see [tools/bisect_harness.py](../tools/bisect_harness.py)) when the bug arrived between two known states.

A loop is "tight" only when all four hold:

- **Red-capable.** It asserts the user's exact symptom, so it can fail for this bug. A loop that only checks "no exception" cannot catch a wrong-value bug.
- **Deterministic.** Same verdict every run, or a pinned, high reproduction rate for nondeterministic bugs (next section).
- **Fast.** Seconds, not minutes. Cut setup, fixture size, and unrelated init until it is.
- **Unattended.** Runs without a human clicking. If a human must act, drive them with a scripted prompt and capture the transcript.

If you catch yourself reading source to form a theory before the command exists, stop. That ordering is the exact failure this loop prevents: it lets a plausible line anchor the whole investigation.

## 3. Make the loop deterministic

Replace every source of variation you are allowed to control:

- **Time.** Inject a clock (a callable `now=`) rather than calling `time.time()` deep in logic. Sleeps do not synchronize; they only change scheduling and may hide the race. For a real wait on a condition, poll the condition with a timeout, never a fixed `sleep` ([condition-based-waiting.md](../upstream/skills/systematic-debugging/condition-based-waiting.md)).
- **Randomness.** Pass an explicit `random.Random(seed)` or the equivalent; never rely on the global generator. Record the seed in the repro.
- **Hash/iteration order.** Dict and set iteration order is an implementation detail that changes with insertion history and, for some `str` keys, with `PYTHONHASHSEED`. If output depends on iteration order, either the order is a contract (sort explicitly) or it is contamination (instrument it). The `flaky` mode of the harness demonstrates this: it shuffles iteration under a controlled seed and reports which seeds fail.
- **Concurrency.** Replace scheduler luck with a barrier or a deterministic single-threaded interleaving that reproduces the bad ordering. `PYTHONHASHSEED` is fixed at interpreter start, so a nondeterminism that lives at import time needs a subprocess per seed.
- **Filesystem / network.** Isolate temp directories; block outbound network. Do not depend on the machine's real clock, locale, or home directory.
- **Environment.** Pin interpreter version, dependency versions, and feature flags. Effective config (what the process sees), not checked-in defaults, is what runs.

## 4. Non-deterministic bugs: raise the rate, then freeze it

The goal for a flake is not a clean repro; it is a **higher reproduction rate you can name**, plus a **seed recipe** that turns it into a repeatable repro. In order:

1. Loop the trigger 50-200 times in-process; measure the pass/fail split. A 50% flake is debuggable; 1% is not yet.
2. Sweep seeds deliberately (seed 0..N), record pass and fail seed lists. The first seed-or-class that reliably fails is your reproduction recipe; everything downstream uses it.
3. Only then reduce the surrounding slowness: fewer iterations tied to the recipe, not to chance.
4. If a probe (a log, a sleep) changes the timing and the flake disappears, that is itself evidence — record it and pick a non-perturbing signal (preserved event stream, barrier, deterministic replay).

Report the flake rate and the seed recipe alongside every conclusion. "It was flaky" is not a finding; "seeds 3, 7, 11, 14 fail of 0..19, and the failing class is empty-after-drain" is.

## 5. Minimize

Shrink the repro to the smallest scenario that still reds. Remove, one at a time, and re-run after each removal:

- Input fields, records, and rows.
- Callers, layers, and middleware.
- Configuration and environment variables.
- Steps in the user's sequence.

Done when **every remaining element is load-bearing**: deleting any one turns the loop green. The minimal repro is two things at once — a smaller hypothesis space (fewer moving parts to suspect) and the cleanest possible regression test.

## 6. Do not write minimization into product code

Minimization is discipline in the *repro*, not a redesign of the *system*. Do not delete production paths to shrink the fixture, and do not add permanent code just to make the loop small. If the only way to shrink the repro is to change product code, that is a strong hint the code has no seam that exercises the real bug — record that as a finding and hand it to the owning engineer.

## 7. Capture positive and negative controls

Before trusting a red, prove it can go green on a case it should not catch, and prove it actually reaches the suspect code:

- **Positive control:** a known-failing input fails the loop. (Red.)
- **Negative control:** a known-good input passes the loop, and a neighbouring valid case passes. (Green.)
- **Reach check:** instrument that the suspect function is actually entered by the repro (a counter, a breakpoint, a tagged log). A loop that never reaches the suspect line cannot prove anything about it.

The [local two-module fixture](../tools/fixtures) carries a clean module for exactly this: it runs the same detector and must stay green at every n, proving the detector is not simply broken.

## Failure boundaries

- **Repro blocked:** record `REPRO_BLOCKED` with what you tried and the smallest artifact you need (redacted capture, access to the matching environment, permission for temporary instrumentation). Do not proceed to hypothesise without a loop.
- **Symptom differs from report:** a loop that finds a different nearby crash is the wrong bug and will produce the wrong fix. Match the user's exact symptom or say the report cannot be reproduced as stated.
- **Production-only:** a local pass does not close a production incident. State reproduced / mitigated / repaired / under investigation separately.
- **Loop changes timing:** record it (see section 4).