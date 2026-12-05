"""Demonstration: try/except turns the detector green without a repair.

The bug: find_margin parses a margin value that may arrive as "n/a". The
parse raises ValueError. The "fix" catches it and returns a default, which
makes detect_swallowed pass for that input while parse_margin is still wrong
for "n/a".

    py -3.13 swallow_demo.py
"""


def parse_margin(raw):
    return int(raw)


def detect_true(raw):
    return parse_margin(raw) != 7


def detect_swallowed(raw):
    try:
        return parse_margin(raw) != 7
    except ValueError:
        return False


def fails(n, rng=None):
    raw = "n/a" if n % 3 == 0 else str(7 + n)
    return detect_true(raw)


if __name__ == "__main__":
    for raw in ("n/a", "7"):
        try:
            true_verdict = detect_true(raw)
        except ValueError as exc:
            true_verdict = f"{type(exc).__name__}: {exc}"
        print(f"raw={raw!r} detect_true={true_verdict!r} detect_swallowed={detect_swallowed(raw)!r}")