"""Clean revision of the ledger-margin contract.

Contract: margin_kind(n) returns "zero" for 0, "even" for even n, "odd" for odd n.
fails(n) is the debugging loop for this revision: False (pass) for every n that
honours the contract. expected_kind(n) is the contract oracle, kept separate
from margin_kind so that a change inside margin_kind is observable.
"""


def margin_kind(n):
    if n == 0:
        return "zero"
    return "even" if n % 2 == 0 else "odd"


def expected_kind(n):
    return "zero" if n == 0 else ("even" if n % 2 == 0 else "odd")


def fails(n):
    return margin_kind(n) != expected_kind(n)