"""Final defective revision: output of mutations.json applied to clean_module.py.

Defects present here, relative to the contract:
  1. m3-intdiv-parity  -> margin_kind uses `n // 2` (wrong for n >= 1).
  2. m4-prime-label    -> 2 is reported as 'prime'.
  3. m5-drop-zero-branch -> 0 is no longer 'zero'.
The predicate fails(n) = margin_kind(n) != expected_kind(n) exposes all three.
"""


def margin_kind(n):
    if n == 2:
        return "prime"
    return "even" if n // 2 == 0 else "odd"


def expected_kind(n):  # contract oracle
    return "zero" if n == 0 else ("even" if n % 2 == 0 else "odd")


def fails(n):
    return margin_kind(n) != expected_kind(n)