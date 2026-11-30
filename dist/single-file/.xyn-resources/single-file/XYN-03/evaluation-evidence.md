# Huashu source findings

Author-side response to the [evaluation questions](evaluation-input.md). The local comparison uses the source manifest's Huashu record, the selected files and the separate upstream license directory.

| Claim | Status | Evidence and scope |
|---|---|---|
| Canonical repository and selected pin | Observed as tracked metadata | `upstream/manifest.json` records `alchaincyf/huashu-design` at `59065698ad63f87ea1532c126c87f488d4f93fd6`. Pinned package homepage and copyright holder corroborate the repository owner. Local hashes establish manifest-to-selection integrity. Remote canonicality depends on pinned upstream evidence. |
| Package version 3.5.0 | Observed | `upstream/sources/huashu-design/package.json` declares `"version": "3.5.0"`. It identifies package metadata at the selected revision. |
| Separately published release 3.5.0 | Unknown from local evidence | The manifest and package version are insufficient. In a separate network-enabled check, `git ls-remote --tags https://github.com/alchaincyf/huashu-design.git 'refs/tags/v3.5.0*'` returned `937113133ae446a69ea19d4ceed6cbd2ed3c7735` for `refs/tags/v3.5.0`. That tag differs from the snapshot pin and does not establish a published release asset. Verify upstream release metadata to settle publication. |
| Permission for every example image | Unknown | `upstream/licenses/huashu-design/LICENSE` gives MIT terms for the upstream software. The selected sources contain no example image. A full clone could include material of different ownership or license. Inspect the source tree and asset-specific terms before distributing it. |
| Local Miori competency works without retrieval | Unknown within this research case | Manifest marks upstream as a development reference. That architecture claim must be corroborated through local resource resolution and a Miori task in a clean network-blocked environment. |

`Get-FileHash -Algorithm SHA256` reproduced the manifest's hashes for `SKILL.md`, `package.json` and `upstream/licenses/huashu-design/LICENSE` respectively as `b7cbdeccff28c339673457bcab7cc5a8961b45cef65f1dda32e3f8b27b370bde`, `0b8f16b6069d8018f440bbc1c3f0554fb4618109206ad3c1af90685455bda049`, and `6d6a2a9caf2e6d2b76974050427053b2892d8aa4c33fd168ce63a537fcee9d96`. The separately observed remote tag is clearly outside the local-only input. No upstream script ran in this exercise.
