"""Deterministic debugging harness for the Mayu native competency.

Two offline modes, standard library only, in-process fixtures only:

  bisect  Find the first integer n for which a module predicate ``fails(n)`` is
          true, and find the first mutation step (from a JSON patch list) after
          which the predicate is red. Prints the half-open [good, bad] interval.

  flaky   Run a predicate many times with a seedable nondeterministic factor and
          report the flake rate plus the passing and failing seeds, so a
          reproduction recipe can be named instead of "it is flaky".

A module is any ``.py`` file that defines ``fails(n)`` (bisect) or
``fails(n, rng)`` (flaky). A patch step is an object
``{"id": str, "find": str, "replace": str}`` applied by literal string
replacement, in list order, exactly once per step.

Exit codes: 0 = expected outcome observed, 1 = outcome not observed (e.g. no
failure found, good revision also red), 2 = usage/input error (argparse or the
SystemExit text), 3 is reserved and currently unused. No network, no
subprocesses, no files written.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import types
from pathlib import Path


# ---------------------------------------------------------------- module loading


def load_source(path: Path) -> str:
    if not path.is_file():
        raise SystemExit(f"error: module not found: {path}")
    return path.read_text(encoding="utf-8")


def exec_module(source: str, name: str) -> types.ModuleType:
    module = types.ModuleType(name)
    code = compile(source, f"<{name}>", "exec")
    exec(code, module.__dict__)
    if not callable(getattr(module, "fails", None)):
        raise SystemExit(f"error: module {name!r} does not define a callable fails(n)")
    return module


def apply_step(source: str, step: dict, index: int) -> str:
    find = step.get("find")
    replace = step.get("replace", "")
    if not isinstance(find, str) or find == "":
        raise SystemExit(f"error: step {index} ({step.get('id')!r}) has no non-empty 'find'")
    if source.count(find) == 1:
        return source.replace(find, replace, 1)
    if find.endswith("\n") and source.endswith(find[:-1]) and source.count(find[:-1]) == 1:
        return source[: -len(find) + 1] + replace
    raise SystemExit(
        f"error: step {index} ({step.get('id')!r}) matches none or many times "
        f"in the working source, expected exactly one"
    )


def first_fail(module: types.ModuleType, low: int, high: int) -> int | None:
    for n in range(low, high + 1):
        if module.fails(n):
            return n
    return None


# ---------------------------------------------------------------- bisect mode


def bisect(args: argparse.Namespace) -> int:
    good_source = load_source(Path(args.good))
    bad_source = load_source(Path(args.bad))
    good = exec_module(good_source, "good_revision")
    bad = exec_module(bad_source, "bad_revision")

    good_first = first_fail(good, args.low, args.high)
    bad_first = first_fail(bad, args.low, args.high)

    print(f"good_revision {args.good} first_failing_n={good_first!r}")
    print(f"bad_revision  {args.bad} first_failing_n={bad_first!r}")
    if good_first is not None:
        print("error: the good revision is red; the interval is not well-founded")
        return 1
    if bad_first is None:
        print(f"error: the bad revision passes every n in [{args.low}, {args.high}]")
        return 1
    good_side = "empty" if bad_first == args.low else f"{args.low}..{bad_first - 1}"
    print(f"n-interval good={good_side} bad={bad_first}..{args.high}")

    if not args.patches:
        return 0

    steps = json.loads(Path(args.patches).read_text(encoding="utf-8"))
    if not isinstance(steps, list) or not steps:
        raise SystemExit("error: patch file must be a non-empty JSON list")

    source = good_source
    last_green = None
    first_red = None
    failing = []
    for index, step in enumerate(steps):
        source = apply_step(source, step, index)
        module = exec_module(source, f"step_{index}")
        n = first_fail(module, args.low, args.high)
        red = n is not None
        print(f"step {index} {str(step.get('id')):24} first_failing_n={n!r}")
        if red:
            failing.append(n)
            if first_red is None:
                first_red = index
        else:
            last_green = index

    if first_red is None:
        print("error: no step made the predicate red")
        return 1
    green_side = "none (the first step already reds)" if last_green is None else f"0..{last_green}"
    print(f"patch-interval green_steps={green_side} red_steps={first_red}..{len(steps) - 1}")
    print(f"patch-interval first_red_step={steps[first_red].get('id')!r} index={first_red}")
    if len(set(failing)) > 1:
        print(f"first_failing_n_changes_across_steps={sorted(set(failing))} (later steps change the symptom)")
    final_first = first_fail(exec_module(source, "final"), args.low, args.high)
    print(f"final_revision first_failing_n={final_first!r} red_for_n={failing}")
    return 0


# ---------------------------------------------------------------- flaky mode


def flaky(args: argparse.Namespace) -> int:
    source = load_source(Path(args.module))
    module = exec_module(source, "flaky_candidate")
    seeds = [args.seed_base + i for i in range(args.runs)]
    passes, fails = [], []
    for seed in seeds:
        if module.fails(seed, random.Random(seed)):
            fails.append(seed)
        else:
            passes.append(seed)
    rate = len(fails) / len(seeds)
    print(f"module {args.module} runs={len(seeds)} seed_base={args.seed_base}")
    print(f"flake_rate={rate:.3f} fails={len(fails)} passes={len(passes)}")
    print(f"failing_seeds={fails}")
    print(f"passing_seeds={passes}")
    if fails and passes:
        print(f"reproduction_recipe=seed {fails[0]} (first failing seed of this sweep)")
        return 0
    if passes and not fails:
        print("error: no failing seed in this sweep; raise runs or widen the seed range")
        return 1
    print("error: every seed failed; this is deterministic, not flaky")
    return 1


# ---------------------------------------------------------------- entrypoint


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bisect_harness.py",
        description="Offline deterministic debugging harness (bisect + flaky).",
    )
    sub = parser.add_subparsers(dest="mode", required=True)

    b = sub.add_parser("bisect", help="find first failing n and the introducing patch step")
    b.add_argument("--good", required=True, help="clean module defining fails(n)")
    b.add_argument("--bad", required=True, help="defective module defining fails(n)")
    b.add_argument("--patches", help="JSON list of {id, find, replace} steps on --good")
    b.add_argument("--low", type=int, default=0)
    b.add_argument("--high", type=int, default=19)
    b.set_defaults(func=bisect)

    f = sub.add_parser("flaky", help="seed sweep a flaky predicate fails(n, rng)")
    f.add_argument("--module", required=True, help="module defining fails(n, rng)")
    f.add_argument("--runs", type=int, default=40)
    f.add_argument("--seed-base", type=int, default=0)
    f.set_defaults(func=flaky)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.mode == "flaky" and args.runs <= 0:
        raise SystemExit("error: --runs must be positive")
    if args.mode == "bisect" and args.low > args.high:
        raise SystemExit("error: --low must be <= --high")
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())