---
name: kaname-release
description: Prepare a versioned release candidate with acceptance, provenance, integrity, and rollback evidence.
---

# Kaname Xyn · Release Management

Prepare, verify, and package release candidates with deterministic provenance, explicit rollback paths, and strict separation between technical readiness (`PASS-to-Handler`) and owner release authorization (`release_authorized`).

## Embedded Upstream Methodologies

- **Branch Completion & Integration Gates** (`finishing-a-development-branch`): Verify clean test suites before integration, present explicit integration options, and never discard or force-push work without explicit authorization.
- **Verification Before Completion** (`verification-before-completion`): Run fresh verification commands at the release boundary; never cite stale or cached test runs as release evidence.
- **Release & Changelog Discipline** (`xyeena-release`, `changesets`): Maintain semantic versioning, changeset/changelog accuracy, artifact checksums (`SHA-256`), and explicit rollback procedures.

## Core Rules

1. **Technical Readiness vs. Authorization:** `PASS-to-Handler` certifies technical readiness only; it never sets `release_authorized: true`. Owner/Handler approval is a separate explicit gate.
2. **Fresh Evidence Only:** Every release checklist item must cite a fresh command, checksum, or verified artifact from the candidate commit/tree.
3. **Rollback Before Tagging:** Document exact rollback commands, previous known-good version/SHA, and blast radius before any release candidate is handed off.
4. **Independent Review:** Submit release manifests and candidate evidence to Rinne (`XYN-13`) for independent verification before handoff to Ritsuka (`XYN-01`).

## References

- [Workflow](WORKFLOW.md) — Step-by-step release candidate preparation, verification, and handoff sequence.
- [Release Checklist & Rollback](references/release-checklist.md) — Candidate verification matrix, checksum manifest, and rollback protocol.
- [Provenance](PROVENANCE.md) — Pinned upstream sources and licenses.
