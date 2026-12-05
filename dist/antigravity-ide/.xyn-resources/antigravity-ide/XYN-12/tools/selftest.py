"""Offline self-test for bisect_harness.py and its fixtures.

Run from this tools/ directory:

    $env:PYTHONDONTWRITEBYTECODE='1'; py -3.13 -B selftest.py

Each check runs the harness (or fixture) as a real subprocess and asserts the
observed exit code or text. Exit 0 only when every check holds; prints one
PASS/FAIL line per check and a final summary count.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PY = sys.executable
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="")


def run(*args: str, env: dict | None = None) -> tuple[int, str]:
    proc = subprocess.run(
        [PY, "-B", *args],
        cwd=HERE,
        env=env or ENV,
        capture_output=True,
        text=True,
    )
    return proc.returncode, proc.stdout + proc.stderr


def main() -> int:
    checks = [
        (
            "bisect multi-defect exit 0 and introducing step",
            ["bisect_harness.py", "bisect", "--good", "fixtures/clean_module.py",
             "--bad", "fixtures/defective_module.py", "--patches", "fixtures/mutations.json"],
            lambda code, out: code == 0 and "first_red_step='m3-intdiv-parity' index=2" in out
            and "green_steps=0..1 red_steps=2..4" in out,
        ),
        (
            "bisect single-cause first failing n == 1",
            ["bisect_harness.py", "bisect", "--good", "fixtures/clean_module.py",
             "--bad", "fixtures/single_defect_module.py"],
            lambda code, out: code == 0 and "first_failing_n=1" in out and "n-interval good=0..0 bad=1..19" in out,
        ),
        (
            "bisect rejects a never-failing bad revision",
            ["bisect_harness.py", "bisect", "--good", "fixtures/clean_module.py",
             "--bad", "fixtures/clean_module.py"],
            lambda code, out: code == 1 and "the bad revision passes every n" in out,
        ),
        (
            "bisect rejects a red good revision",
            ["bisect_harness.py", "bisect", "--good", "fixtures/defective_module.py",
             "--bad", "fixtures/defective_module.py"],
            lambda code, out: code == 1 and "the good revision is red" in out,
        ),
        (
            "flaky sweep is deterministic and matches seeds.json",
            ["bisect_harness.py", "flaky", "--module", "fixtures/flaky_predicate.py",
             "--runs", "40", "--seed-base", "0"],
            lambda code, out: code == 0 and "flake_rate=0.575 fails=23 passes=17" in out
            and "reproduction_recipe=seed 1" in out,
        ),
        (
            "flaky rejects a sweep with no failure",
            ["bisect_harness.py", "flaky", "--module", "fixtures/flaky_predicate.py",
             "--runs", "1", "--seed-base", "0"],
            lambda code, out: code == 1 and "no failing seed in this sweep" in out,
        ),
        (
            "faithful set-order cause flips with hash seed",
            ["fixtures/set_order_probe.py"],
            lambda code, out: code == 0 and "fails=True" in out,
        ),
        (
            "swallow demo hides the signal without repair",
            ["fixtures/swallow_demo.py"],
            lambda code, out: code == 0 and "detect_true=\"ValueError" in out and "detect_swallowed=False" in out,
        ),
    ]

    failures = 0
    for name, args, accept in checks:
        env = ENV
        if args[0].endswith("set_order_probe.py"):
            env = dict(ENV, PYTHONHASHSEED="0")
        code, out = run(*args, env=env)
        ok = accept(code, out)
        failures += 0 if ok else 1
        print(f"{'PASS' if ok else 'FAIL'}  {name}  (exit={code})")

    # determinism: same flaky command twice gives identical pass/fail lines
    a = run("bisect_harness.py", "flaky", "--module", "fixtures/flaky_predicate.py", "--runs", "40")[1]
    b = run("bisect_harness.py", "flaky", "--module", "fixtures/flaky_predicate.py", "--runs", "40")[1]
    same = a.splitlines() == b.splitlines()
    failures += 0 if same else 1
    print(f"{'PASS' if same else 'FAIL'}  flaky output is byte-identical across runs")

    print(f"summary passes={len(checks) + 1 - failures} failures={failures}")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())