# Isolate the cause: bisection, differentials, and one-variable experiments

Once a deterministic loop exists, the question changes from "what is wrong?" to "**which one difference explains it?**" Isolation is the discipline of cutting the suspect space in half — by history, by input, by environment, by code — until one difference remains. Each cut must be a controlled experiment with a prediction; an edit pile you test at the end is not isolation.

Upstream method this refines: Superior `superior-debugging/references/evidence-driven-diagnosis.md` (split the search space, change one variable) and `xyeena-debug/references/procedure.md` (rank at most three discriminating hypotheses before editing).

## 1. The four axes of isolation

| Axis | Question it answers | Technique | Failure mode if misused |
|---|---|---|---|
| History | Which change introduced it? | `git bisect`; code-level patch-list bisect | Unstable pass/fail criterion poisons every step |
| Input | Which minimal input/data triggers it? | Input minimization; differential old vs new input | Testing an input that is not load-bearing |
| Environment | Which platform/config difference? | One deliberate env difference (OS, runtime, flag, clock) | Two changes at once, can't attribute |
| Code | Which layer/symbol? | Boundary instrumentation; dependency removal | Removing the very code that holds the bug |

Start with the axis that halves fastest. A last-known-good revision makes history the cheapest cut; a bug only in production makes environment the first suspect; an "only for some rows" report makes input first.

## 2. History bisect

History bisect is only sound when all three hold:

1. **A stable criterion.** The same loop command returns a clean pass/fail for each revision. If it flakes, pin a seed recipe and repeat until the verdict is stable, or bisect is meaningless.
2. **A runnable window.** Every midpoint revision must build and run. Broken intermediate commits, dependency changes, schema migrations, and config/flag changes can make a revision untestable — mark those `skip`, and treat each skip as a hole in the evidence.
3. **A specific question.** "When did it break" must mean "first revision where the failure loop reds", not "first suspicious commit near the report date."

`git bisect` mechanizes the binary search over linear history. For a non-linear or unavailable history — squashed imports, a vendor drop, a generated file, a data pipeline — bisect over the **list of mutation steps** yourself. The bundled harness does this in a single process over a JSON patch list, with no git and no network, and prints the `[good, bad]` interval so the introducing step is named exactly:

```text
py -3.13 tools/bisect_harness.py bisect --good fixtures/clean_module.py --bad fixtures/defective_module.py
```

What it actually proves: the first failing `n` and the first patch index after which the predicate stays failing. What it does **not** prove: that the patch is the semantic cause in the real system — that still needs a hypothesis and a one-variable check on the full path. A bisect finds *where*; it does not by itself explain *why*.

Rules for reading a bisect:

- The introducing step is the first **bad** boundary. The commit/step just before it is the last good. Report both.
- A correlated change is not a cause. Before reverting, confirm the specific behavioral change that violates the invariant.
- Later work may depend on the introducing change; do not blind-revert. Identify the sub-change and repair at the owning boundary.
- If the bisect lands on a merge or a generated file, re-bisect inside it (patch list, generated-input diff) rather than declaring the merge the cause.

## 3. Differential isolation

A differential run compares the **same input** through two states and diffs the results:

- **old revision vs new revision** (classic regression),
- **working config vs failing config** (one flag flipped),
- **working data vs failing data**,
- **Linux vs Windows**, **interpreter A vs B**.

The value is the diff, not the two outputs in isolation. Diff at the *behavioral* level (output value, first divergent line of a trace, which branch fired), not only at the exit status. Two runs that both exit 0 but produce different bytes are still a differential finding.

## 4. One-variable experiments

A hypothesis earns its keep by the change it predicts when you alter exactly one thing:

- Change the suspected **condition** → bug should appear or vanish predictably.
- Remove the suspected **cause** → bug should vanish; restore it → bug returns.
- Strengthen the suspected **amplifier** (e.g. force the race window wider, force the cache to be stale) → bug should get worse.

Hold every other variable fixed. If you must change two things to get a result, you have learned nothing about either. If the "one variable" is itself a bundle (a version bump that also changed config), split it further or record that the cut was coarse.

Confirm causality only when **all** of these hold:

- the original repro no longer fails;
- a regression check fails without the repair and passes with it (when practical);
- the explanation covers every material observation, including why the *unaffected* cases worked;
- nearby contracts still behave.

That last bullet is the one usually skipped: an explanation that accounts for the failure but not for the passing neighbours is incomplete and usually half-right.

## 5. Reading the interval and the ledger

Keep the isolation as a ledger so the final write-up can show reasoning, not just a conclusion:

| Step | Axis | Variable changed | Prediction | Observed | Verdict |
|---|---|---|---|---|---|
| 1 | History | bisect good..bad | first red at step k | first red = step 4 | narrows to patch 4 |
| 2 | Code | remove patch 4 | green | still red | patch 4 is adaptation, not cause |
| 3 | Code | remove patch 4 + patch 3 | green | green | cause is in step 3-4 boundary |

The ledger is what lets a reviewer (Rinne) and a contested-claim owner (Reika) check that the cause was narrowed by experiment, not asserted. The first plausible red is never the conclusion; it is an entry in the ledger.

## Failure boundaries

- **Flaky loop:** no bisect. Stabilize by seed recipe first (see [reproduce-and-minimize.md](reproduce-and-minimize.md)).
- **Untestable window:** many skipped revisions means the bisect names an interval, not a revision. Report the interval and the skips.
- **No last-known-good:** history axis is unavailable; say so and move to input/environment/code.
- **Bisect disagrees with hypothesis:** the hypothesis is wrong; update the ledger visibly (Mayu's soul: change position when evidence changes) rather than bending the reading.