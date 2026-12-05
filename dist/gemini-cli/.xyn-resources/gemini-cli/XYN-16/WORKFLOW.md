# Kaname Xyn · Release Workflow

## 1. Pre-Flight & Candidate Freeze
1. Confirm exact target commit/tree SHA, branch state (`git status`), and scope of changes since the previous release.
2. Verify all required specialist deliverables have independent QA verdicts (`PASS` or `PASS_WITH_LIMITATIONS` with explicit owner acceptance).
3. Block immediately (`BLOCKED`) if any `FAIL`, `NOT_TESTED`, or unresolved security/migration blocker remains.

## 2. Candidate Packaging & Integrity
1. Run deterministic build/adapter generation (`build_adapters.py`) and confirm zero drift (`--check`).
2. Generate or verify artifact checksums (`MANIFEST_SHA256` / `make_manifest.py`) and public-release secret scans (`scan_public_release.py`).
3. Verify changelog / release notes match actual commits and breaking changes; no fabricated metrics or unverified claims.

## 3. Fresh Verification Boundary
1. Execute the full relevant verification suite on the exact frozen candidate (never on an earlier commit).
2. Confirm clean-environment / install-matrix parity across supported targets.
3. Record exact command, exit code, and scope in the release packet.

## 4. Rollback Plan & Handler Handoff
1. Document:
   - Previous known-good tag/commit SHA.
   - Exact rollback procedure (revert commit, artifact restore, or migration down-step).
   - Post-release smoke checks and abort criteria.
2. Submit the release packet to Rinne (`XYN-13`) for independent QA audit.
3. Return `PASS-to-Handler` (with `release_authorized: false`) to Ritsuka (`XYN-01`) for owner decision.
