# Huashu source findings

Author-side response to the [evaluation questions](evaluation-input.md). The local comparison uses the bundled source record, selected files, and license.

| Claim | Status | Evidence and scope |
|---|---|---|
| Canonical repository and selected pin | Observed as tracked metadata | `references/huashu-design/source-record.json` records `alchaincyf/huashu-design` at `59065698ad63f87ea1532c126c87f488d4f93fd6`. Pinned package homepage and copyright holder corroborate the repository owner. Local hashes establish manifest-to-selection integrity. Remote canonicality depends on pinned upstream evidence. |
| Package version 3.5.0 | Observed | `references/huashu-design/package.json` declares `"version": "3.5.0"`. It identifies package metadata at the selected revision. |
| Separately published release 3.5.0 | Unknown from local evidence | The manifest and package version are insufficient. No matching release tag was recorded in the pinned source record. A separate current release-metadata check is needed to establish publication. |
| Permission for every example image | Unknown | `references/huashu-design/LICENSE` gives MIT terms for the upstream software. The selected source inventory contains no example image. A full clone could include material of different ownership or license. Inspect the source tree and asset-specific terms before distributing it. |
| Local Miori competency works without retrieval | Unknown within this research case | Manifest marks upstream as a development reference. That architecture claim must be corroborated through local resource resolution and a Miori task in a clean network-blocked environment. |

The SHA-256 values in `references/huashu-design/source-record.json` cover the selected `SKILL.md`, package metadata, and license. No upstream script ran in this exercise.
