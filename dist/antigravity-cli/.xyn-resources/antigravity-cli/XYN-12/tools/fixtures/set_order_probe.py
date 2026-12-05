"""Faithful reproduction of the modelled bug: set iteration order.

The symptom depends on the interpreter hash seed, not on the input. Show it:

    $env:PYTHONHASHSEED=1; py -3.13 set_order_probe.py
    $env:PYTHONHASHSEED=0; py -3.13 set_order_probe.py

This is the root cause of the modelled flake; the seeded sweep in
flaky_predicate.py is the reproducible recipe standing in for it.
"""

EXPECTED_OWNER = "tenant-a"


def attest(owners):
    return next(iter(owners))


def fails(n, rng=None):
    return attest({"tenant-a", "tenant-b"}) != EXPECTED_OWNER


if __name__ == "__main__":
    owners = {"tenant-a", "tenant-b"}
    print(f"iteration={list(owners)} first={attest(owners)} fails={fails(0)}")