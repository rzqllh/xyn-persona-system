# bisect_harness.py

A small, deterministic, offline debugging harness for the Mayu competency. Standard library only, in-process fixtures only, no network, no subprocesses, no files written. It exists to make two categories of debugging mechanically reproducible:

- **`bisect`** — turn "it broke sometime between these states" into a named `n` interval and a named introducing change.
- **`flaky`** — turn "it fails sometimes" into a seed recipe with a rate, so every later step can be run against a seed that fails on demand.

Both modes follow the methodology in [../WORKFLOW.md](../WORKFLOW.md) and the references under [../references/](../references/).

## Run

Always from this `tools/` directory, with Python 3.13 and no bytecode written:

```text
$env:PYTHONDONTWRITEBYTECODE='1'
py -3.13 -B bisect_harness.py --help
```

## Module contract

A candidate module is any `.py` file that defines:

- `bisect` mode: `fails(n) -> bool` (True means the revision violates the contract for that `n`).
- `flaky` mode: `fails(n, rng) -> bool`, where `rng` is a `random.Random(seed)` built from the sweep seed. The function must use `rng` (or another seedable source) and must not read the wall clock or global `random`.

A patch step in `--patches` is a JSON object:

```json
{"id": "m3-intdiv-parity", "find": "exact text", "replace": "new text"}
```

Steps apply in list order by literal string replacement, exactly once each (a `find` that matches zero or several times fails closed). Patches always apply to the **`--good`** source, not to `--bad`.

## What `bisect` does

1. Loads `--good` and `--bad` modules, evaluates `fails(n)` for every `n` in `[--low, --high]` (default `0..19`).
2. Prints the first failing `n` for each and the `n-interval`. Fails closed (exit 1) if the good revision is already red or the bad revision never fails.
3. If `--patches` is given, applies each step to the `--good` source and prints the first failing `n` after each step.
4. Prints the `patch-interval`: the last all-green step index and the first red step index, with the introducing step's `id`. If the first failing `n` changes across steps, it says so — that is the signal that a later step changed the symptom (an amplifier), and it should not be conflated with the introducing step.

It prints the **interval**, not a report: the introducing step is where to look, and the references require a separate one-variable check to explain why.

## What `flaky` does

1. Loads `--module` and runs `fails(seed, Random(seed))` for `seed_base .. seed_base + runs - 1`.
2. Prints the flake rate, the failing and passing seed lists (a near-identical output line every run: the harness itself is deterministic), and a reproduction recipe = first failing seed.
3. Fails closed (exit 1) if no seed fails or if every seed fails (the latter is deterministic, not flaky).

Every number is reproducible: the same command prints the same pass/fail lists.

## Exit codes

| Code | Meaning |
|---|---|
| `0` | Expected outcome observed (interval found / flake reproduced) |
| `1` | Outcome not observed, or an input made the question ill-founded (good red, no failure, no flake) |
| `2` | Usage or input error (argparse, missing module, patch not applied exactly once) |

## Exact output (this run)

Python 3.13.13, Windows, offline, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONHASHSEED` unset.

`bisect` with the multi-defect revision and the patch list:

```text
py -3.13 -B bisect_harness.py bisect --good fixtures/clean_module.py --bad fixtures/defective_module.py --patches fixtures/mutations.json
```

```text
good_revision fixtures/clean_module.py first_failing_n=None
bad_revision  fixtures/defective_module.py first_failing_n=0
n-interval good=empty bad=0..19
step 0 m1-docstring-tighten     first_failing_n=None
step 1 m2-comment-only          first_failing_n=None
step 2 m3-intdiv-parity         first_failing_n=1
step 3 m4-prime-label           first_failing_n=1
step 4 m5-drop-zero-branch      first_failing_n=0
patch-interval green_steps=0..1 red_steps=2..4
patch-interval first_red_step='m3-intdiv-parity' index=2
first_failing_n_changes_across_steps=[0, 1] (later steps change the symptom)
final_revision first_failing_n=0 red_for_n=[1, 1, 0]
```

Exit status `0`. Reading it: steps 0-1 are non-behavioural controls (docstring, comment); step 2 (`m3-intdiv-parity`) is the first red (`n=1`) and the introducing change; steps 3-4 keep the predicate red, and step 4 changes the first failing `n` to `0`, which is an *additional* defect that would mislead a report that stopped at "first failing n".

`bisect` with the single-cause revision (plain connection between `--good` and `--bad`):

```text
py -3.13 -B bisect_harness.py bisect --good fixtures/clean_module.py --bad fixtures/single_defect_module.py
```

```text
good_revision fixtures/clean_module.py first_failing_n=None
bad_revision  fixtures/single_defect_module.py first_failing_n=1
n-interval good=0..0 bad=1..19
```

Exit status `0`.

`flaky` sweep:

```text
py -3.13 -B bisect_harness.py flaky --module fixtures/flaky_predicate.py --runs 40 --seed-base 0
```

```text
module fixtures/flaky_predicate.py runs=40 seed_base=0
flake_rate=0.575 fails=23 passes=17
failing_seeds=[1, 2, 3, 4, 6, 8, 10, 14, 15, 18, 19, 20, 21, 22, 26, 28, 29, 31, 32, 33, 36, 37, 39]
passing_seeds=[0, 5, 7, 9, 11, 12, 13, 16, 17, 23, 24, 25, 27, 30, 34, 35, 38]
reproduction_recipe=seed 1 (first failing seed of this sweep)
```

Exit status `0`. Reproduction recipe: seed `1` fails, seed `0` passes; both are re-runnable and per-seed verdicts are stable. `fixtures/seeds.json` records the expected `fails=23`, first failing seed `1`, first passing seed `0`, and a script-on-demand check asserts them (drift in the fixture would fail that check).

## Control runs (proving the harness does what it says)

| Control | Command | Observed |
|---|---|---|
| Good revision really green | `bisect --good clean_module.py --bad clean_module.py` | `error: the bad revision passes every n in [0, 19]`, exit `1` |
| Red good revision fails closed | `bisect --good defective_module.py --bad defective_module.py` | `error: the good revision is red; the interval is not well-founded`, exit `1` |
| No flake fails closed | `flaky --module flaky_predicate.py --runs 1 --seed-base 0` | `error: no failing seed in this sweep; raise runs or widen the seed range`, exit `1` |
| Determinism | `flaky ... --runs 40` twice | `flake_rate=0.575 fails=23 passes=17` both times |
| Faithful set-order cause | `$env:PYTHONHASHSEED=0; py -3.13 -B fixtures/set_order_probe.py` | `iteration=['tenant-b', 'tenant-a'] first=tenant-b fails=True` |
| Same, passing seed | `$env:PYTHONHASHSEED=1; py -3.13 -B fixtures/set_order_probe.py` | `iteration=['tenant-a', 'tenant-b'] first=tenant-a fails=False` |
| Swallow hides the signal | `py -3.13 -B fixtures/swallow_demo.py` | `detect_true="ValueError: ..." detect_swallowed=False` |

## Self-test

One command re-verifies every claim in the control table above (real subprocesses, no network):

```text
py -3.13 -B selftest.py
```

Observed: `summary passes=9 failures=0`, exit `0`. Re-run it before trusting any output quoted here.

## Fixtures

| File | Purpose |
|---|---|
| `clean_module.py` | Contract-honouring revision; the `--good` side and the always-green control |
| `mutations.json` | Ordered patch list applied to `clean_module.py`; two green controls then three altering steps |
| `defective_module.py` | Output of `mutations.json` applied to `clean_module.py` (multi-defect `--bad`) |
| `single_defect_module.py` | Self-contained one-cause `--bad` sample for the plain bisect |
| `flaky_predicate.py` | Seeded stand-in for a set-iteration-order flake (`fails(n, rng)`) |
| `set_order_probe.py` | Faithful reproduction of the modelled cause: real set iteration order varies by `PYTHONHASHSEED` |
| `swallow_demo.py` | Shows `try/except` turning a detector green without a repair |
| `seeds.json` | Pinned sweep expectations, checked by the script above |

## Limits

- The model is an in-process function `fails(n)`: it proves *the method* (first failing input, introducing change, flake rate, seed recipe). It does not prove how a real `git bisect`, a database, or a live service behaves.
- `flaky_predicate.py` uses a seeded `random.Random` as a stand-in for unspecified set iteration order; it is not itself a race or a clock read. `set_order_probe.py` is the faithful cause and must be run as a subprocess per hash seed.
- Patch steps are textual, not semantic. A step that matches exactly in the fixture can match many places in a real file; the harness fails closed on ambiguity, but the real bisect still needs a stable criterion and a runnable window (see [../references/isolate-and-bisect.md](../references/isolate-and-bisect.md)).
