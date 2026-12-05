"""Self-contained --bad sample: clean_module.py with one bug already applied.

Equivalent to applying `m3-intdiv-parity` from mutations.json by hand. Running
`bisect --good clean_module.py --bad single_defect_module.py` shows the first
failing n; add `--patches mutations.json` to isolate the introducing step.
"""


def margin_kind(n):
    if n == 0:
        return "zero"
    return "even" if n // 2 == 0 else "odd"


def expected_kind(n):
    return "zero" if n == 0 else ("even" if n % 2 == 0 else "odd")


def fails(n):
    return margin_kind(n) != expected_kind(n)