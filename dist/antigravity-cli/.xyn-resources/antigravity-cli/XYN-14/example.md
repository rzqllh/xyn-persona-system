# Worked audit

The candidate X2 changes how jobs recover after a worker disconnects. Required criterion Q-01 permits at most one committed artifact when two retries race. The maker attaches a passing single-worker test receipt for X1. On X2, two workers can read the same pending row before either commits, and writes at the artifact store use distinct keys. The following review is an evaluation fixture.

| Criterion | Evidence | Result |
|---|---|---|
| Q-01, at most one committed artifact | X2 worker flow performs read and artifact creation without an atomic claim or common idempotency key. Both permitted workers can reach artifact creation. | FAIL for the reachable invariant violation. Exercise the two-worker interleaving in regression. |
| Q-02, X2 regression coverage | Receipt identifies X1 and a single worker. | NOT_TESTED by the supplied receipt. |

An independent reviewer can report the Q-01 finding with the two-worker interleaving even if the fixture provides no execution trace. A future passing run must identify X2 or its successor and assert artifact count under controlled overlap. Ritsuka routes remediation and review. The audit conveys evidence about the gate and carries no owner approval.
