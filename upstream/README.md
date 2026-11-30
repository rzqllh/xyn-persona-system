# Upstream development references

[manifest.json](manifest.json) identifies selected sources by canonical repository, commit, license material and exact file hash. These partial snapshots are for maintainer review and attribution. Persona entrypoints and procedures live under `personas/*/competencies/`. Adapter distributions carry local competencies in `.xyn-resources/`.

`persona_consumers` lists personas whose provenance documents a method adopted from the source. `research_candidates_for` lists considered or contextual sources that do not contribute a distinct method to the persona. A provenance file may also contain a pinned research citation without a redistributed snapshot. See the [research A](../docs/audits/native-upstream-research-a.md) and [research B](../docs/audits/native-upstream-research-b.md) records for selection and license boundaries. Git tags and package versions are separate evidence.

## Maintainer review

1. Run `python tools/maintenance/upstream.py check` for an offline inventory and byte hash check.
2. Run `python tools/maintenance/upstream.py compare <source> --diff` to compare the selected paths with the current remote HEAD. Use `--revision <full-sha>` for a specific candidate. This read-only step uses Git and GitHub access.
3. Review changed or removed paths, new relevant files, path-level licenses and notices, dependency changes, and security implications before adopting any changes. Inspect code as text before adapting it.
4. Update approved reference bytes, legal material, file hashes, pin metadata, and affected persona provenance together. Run the inventory check, affected persona evaluations, and the adapter parity check. Have the result reviewed independently.

The comparison reports changes in previously selected paths. Review of new files and security and license implications is a maintainer decision. Neither the runtime nor the review command automatically installs, executes, or updates upstream packages.
