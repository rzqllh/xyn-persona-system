# Timing, concurrency, nondeterminism, and environment drift

A large share of "intermittent" bugs are not mysterious — they are **schedule-dependent** or **environment-dependent**. They fail when an ordering, a clock, or a config differs from the one the author observed once. This reference is how to reproduce, classify, and prove those without lying to yourself with sleeps and retries.

Upstream method this refines: Superpowers `condition-based-waiting.md` (wait for the condition, not a guess) and `superior-debugging/references/runtime-and-distributed-failures.md`.

## 1. Sleeps are not synchronization

A test or fix that does `sleep(50ms)` and hopes the other side finished is a race dressed up as determinism. It passes on a fast idle laptop and fails on a loaded CI box. Rules:

- **Wait on the condition you actually care about**, with a timeout: poll until the event/state/count exists, then assert. A timed wait is allowed *after* a condition-based wait only when the timed behavior itself is under test (e.g. a debounce interval), and only when the why is written down next to it.
- **A sleep in a fix changes scheduling**; it can make a race *less* likely without removing it. Mark it as a mitigation, not a repair, and keep hunting for the missing synchronization.
- **A barrier beats both** when you need a specific interleaving: coordinate N workers at one point so the bad ordering is *forced*, not hoped for.

## 2. Reproduce nondeterminism with a seed recipe

For a flake, in-process repetition turns "sometimes" into a number; seed sweeping turns that number into a recipe:

1. Repeat the trigger N times, record pass/fail → **flake rate**.
2. Sweep seeds 0..N, record the pass list and fail list.
3. If a seed class fails reliably (e.g. all seeds where the bucket `n % k == 0`), you have a **reproduction recipe** that is deterministic enough to debug against.
4. Every downstream claim cites the recipe: "fails for seeds 3,7,11,14 of 0..19, class = empty-after-drain", not "it's flaky".

The `flaky` mode of the bundled [harness](../tools/bisect_harness.py) does exactly this on a controlled nondeterministic predicate: it shuffles iteration order under a seed and reports the rate plus the exact passing and failing seeds. Read its output before trusting any flake diagnosis — if you cannot produce this table for the real bug, you have not yet bound the nondeterminism.

Note for Python: in CPython, `PYTHONHASHSEED` is fixed at interpreter start. If iteration-order nondeterminism lives at *import time* (module-level dict/set built from strings), an in-process seed flipper cannot reach it; run one subprocess per `PYTHONHASHSEED` value and compare.

## 3. Concurrency bug classes and what each needs

| Class | Signature | Targeted reproduction | Common wrong repair |
|---|---|---|---|
| Lost update | Two read-modify-write, last wins | Barrier both readers before the writes | Add a sleep; still last-wins |
| Check-then-act (TOCTOU) | "exists?" then "create" | Interleave: pass the check, act after the other side changed state | Guard only at one caller |
| Duplicate delivery / effect | Same message applied twice | Deliver twice; assert single durable effect | Swallow the second exception |
| Deadlock / lock inversion | Runs hang under specific ordering | Acquire locks in opposite order concurrently | Retry until it "usually" passes |
| Stale read (cache/replica) | Reads an old value for a window | Write, then read inside the drift window | Clear the cache on every read |
| Work outlives its owner | Background task outlives request/connection | Cancel mid-flight; observe the orphan's effect | Ignore in logs |
| Ordering assumption | Output depends on iteration/arrival order | Shuffle arrival (seed) | Sort only at the display layer |

For each, the confirming evidence is **the end state**, not the absence of an exception. Run the coordinated attempts on the same key/item and assert the invariant after: exactly one reservation, one durable effect, the post-commit value visible.

## 4. Environment drift

"The same code works for me" is usually a difference between **effective** environments. Compare what the process actually sees, not what is checked in:

- Interpreter/runtime **version** and dependency resolution (lock file vs installed).
- **Env vars by presence/effect**, never by secret value. Use a redacted diff of non-sensitive keys.
- **Feature flags**, release channel, and config precedence (which file won).
- **OS / libc / filesystem semantics**: path separators (`\` vs `/`, the exact bust in the persona's existing path-label fixture), case sensitivity, symlink behavior, atomic-rename support.
- **Locale, timezone, encoding**: default encoding, `str` vs `bytes` sorting, DST.
- **Multiprocessing start method** (fork/spawn/forkserver): changes what is inherited and what must be picklable. A bug that only appears under `spawn` is a platform/start-method difference, not magic.
- **Clock and clock skew**, NTP steps, and monotonic vs wall clock for timeouts.
- **Network policy / proxy / TLS trust store**: but only with authorization to test, and never by replaying destructive requests.

Bisection over binaries can narrow drift: compare the same binary in each environment, then one config difference at a time until the loop flips. The first difference that flips red→green (or green→red) is the environment axis; then hypothesize *why* it matters.

## 5. Scheduling perturbation as evidence

If adding a log, a sleep, or a debugger attachment makes the bug vanish, you have not failed — you have evidence that the bug is timing-dependent. Record it explicitly and then choose a measurement that does not perturb the schedule:

- a barrier that forces the interleaving,
- a preserved event stream written to a side file,
- deterministic replay of the recorded interleaving,
- a counter incremented without serialized I/O.

Do not conclude "the fix is the log" or "the fix is the sleep."

## Failure boundaries

- **Cannot force the interleaving:** report `n/N` reproduction rate and the seed recipe; do not claim a causal fix.
- **Flake < 1% and not raisable:** report `REPRO_BLOCKED_RATE`; the next step is access to the matching environment, not guessing.
- **Platform-only:** fix the platform-conditional behavior at the boundary that owns it; do not paper over with a platform check at a random call site.
- **Probe-sensitive:** keep the perturbation note in the report; the reviewer must know the evidence was schedule-sensitive.