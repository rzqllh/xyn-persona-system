"""Seedable nondeterministic predicate for the flaky mode of bisect_harness.py.

The modelled real bug: attest(owners) returns the FIRST owner it encounters
while iterating a ``set``. Set iteration order is unspecified and stable only
for a given hash seed, so sometimes the wrong owner lands first. This fixture
uses a seeded ``random.Random`` as a deterministic stand-in for that
unspecified order (see set_order_probe.py for the faithful version).

fails(n, rng) is the harness signature: True means the symptom was observed
for this sweep seed. Because the only input that varies is the seed, any
verdict is exactly reproducible from the seed.

Known limitation, by design: this fixture does NOT contain a real race or a
clock read. It demonstrates the seed-sweep *method* (rate + recipe), not a
specific concurrency mechanism.
"""

EXPECTED_OWNER = "tenant-a"


def attest(owners_iterable):
    return next(iter(owners_iterable))


def assert_single_owner(rng):
    order = sorted({"tenant-a", "tenant-b"})
    rng.shuffle(order)
    if rng.random() < 0.25:
        order.insert(0, "tenant-b")
    return attest(order)


def fails(n, rng):
    return assert_single_owner(rng) != EXPECTED_OWNER