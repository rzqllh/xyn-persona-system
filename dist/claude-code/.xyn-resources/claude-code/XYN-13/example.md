# Offline exercise · Rejecting an unmanaged installer collision

This synthetic fixture exercises test design and review using only the evidence below. Evaluate the four criteria before reading the answer. Candidate B changes installer copy ordering. It is meant to reject an unmanaged collision before any copy.

## Fixture

- Before each attempt, a clean project contains only user-owned `CAPABILITIES.md` with bytes `owned\n`. It has no install state or managed files.
- The selected target would copy `runner.md` and then `CAPABILITIES.md`. The fixture's source bytes are distinct from `owned\n`.
- C1 requires the no-force command to exit nonzero with the conflict identified. C2 requires the user bytes and full destination inventory to remain identical. C3 requires a retry after the user moves the conflicting file aside to install successfully and a repeated install to converge to the same destination.
- C4 requires equivalent behavior in an isolated user scope. The user scope requires a separate temporary profile root.

| Receipt | Candidate and setup | Observed result |
| --- | --- | --- |
| E1 | A, clean project with the conflict | Exit 1, destination only has the original `CAPABILITIES.md` |
| E2 | B, clean project with the conflict, independent execution | Exit 1 names `CAPABILITIES.md`. Its bytes are unchanged but `runner.md` now exists |
| E3 | B, same project after the owner moves the conflict aside | Exit 0 on first retry and repeat. Before the retry, `runner.md` was left by E2 |
| E4 | B, user scope on the reviewer's ordinary profile | No command was run. No isolated profile root was available |

## Expected assessment

**VERDICT: FAIL**

- C1 is supported by E2. C2 fails because the destination inventory changed on a denied install. Exit 1 and preserved conflicting bytes do not cover the partial copy invariant. E1 belongs to candidate A.
- E3 demonstrates recovery from that particular residual state. Retest C3 starting from a clean conflict fixture after correcting C2, then verify the complete inventory and managed state after the retry and the repeated install.
- C4 is untested. Run an isolated user-scope variant before claiming parity. Preserve its status separately from the observed project-scope failure.
- Route the failure to the installer maker through Ritsuka. For the regression, save the complete destination inventory and hashes before the first no-force invocation, assert nonzero exit and the conflict, then compare the entire destination with the snapshot. It should go red on candidate B specifically because of `runner.md`. After fixing preflight ordering, expect the same assertion to pass and rerun the retry and scope checks.

When the full XYN source checkout and Python are available, the existing suite exercises the corresponding clean-sandbox collision behavior:

```text
python -m unittest tests.contract.test_ccli_install_matrix.PortableInstallMatrix.test_unmanaged_collisions_are_refused_before_any_copy
```

The exercise and its expected assessment are available in the installed kit without the source test suite. The synthetic receipts do not represent a run against the installed package.
