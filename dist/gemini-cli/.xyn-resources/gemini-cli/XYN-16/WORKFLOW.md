# Release candidate and distribution gate

## Establish release inputs

Identify prior release tag, exact candidate commit/tree, target platforms, owned distribution surfaces and independent evidence. From the actual change set and project policy propose SemVer: breaking contract change is major, backward-compatible capability is minor, compatible correction is patch, subject to the project's pre-1.0 policy. Cross-check package metadata, docs, generated artifacts and tag intent. Use reviewed user-facing notes for compatibility, upgrade requirements, fixed defects, material limitations and rollback.

## Build and verify a candidate

1. Produce distributions from the agreed source and locked build prerequisites, using a clean workspace. Rebuild independently under the same declared conditions where reproducibility is required. Record digests per artifact and any normalization policy when comparing archives. Capture file manifest and license/provenance notices.
2. Run compatibility/install/uninstall checks on test targets, plus a package smoke test after install. Use preflight, independent stage verdicts, token checks and Handler decision according to XYN governance. Verify evidence ties to the same candidate revision. If candidate bytes, source or affected gate inputs change, refresh the relevant evidence.
3. Verify signature or attestation when available and required. Confirm artifact digest, expected signer identity and allowed build source. A matching checksum alone verifies content identity against the trusted recorded digest. Signing, publication and deployment follow explicit authorization.
4. Plan rollback for code, config and schema separately. Identify the last known-good verified artifact, compatibility of data migrations, restoration steps and operator. Name symptoms and thresholds for abort, monitoring and escalation. Keep ambiguous deploy outcomes unresolved until the host supplies evidence.
5. Assemble a decision packet with version, changes, artifacts, integrity, platforms, QA, provenance, rollback and known limitations. An admission result is input to the Handler. Preserve release state unless the authorized decision and required gate evidence are recorded.

## Acceptance case and handoff

For a patch candidate on Windows and Linux, verify metadata and changelog, compare repeat builds, install/uninstall from the archive, and supply artifact hash and target evidence. Deliberately simulate a mismatched artifact and missing rollback evidence in the fixture; both suspend promotion. Demonstrate where to record the Handler's actual decision without producing a publish action from a test.

Ritsuko supplies infrastructure and recovery evidence, Sae reviews integrity and permission concerns, Rinne provides independent verification and Reika audits the release gates. Send approved changelog context to Fumika. Keep unobserved production steps marked pending. No destructive branch change or publish is implicit in candidate preparation.
