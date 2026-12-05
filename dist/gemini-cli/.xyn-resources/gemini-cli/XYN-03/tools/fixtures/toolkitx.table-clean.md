# Toolkit X table form - clean fixture

Fictional research note that uses the table form for both claims and the contradiction record, with the source ledger kept as JSON. Expects `PASS: 0 error(s), 0 warning(s)`.

Source ledger: [toolkitx.ledger-clean.json](toolkitx.ledger-clean.json).

| ID | Claim | Source | Confidence | State | Locator |
|---|---|---|---|---|---|
| C-01 | The Toolkit X v2.4 release page announces network-backed export | S-01 | high | Observed | https://github.example.org/acme/toolkitx/releases/tag/v2.4#notes |
| C-02 | The unreleased default-branch changelog lists export-from-local-cache (commit a18) | S-02 | medium | Observed | https://github.example.org/acme/toolkitx@a18:CHANGELOG.md#unreleased |
| C-03 | Offline export appears in the v2.4 implementation even though the v2.4 notes describe the network path | S-02, S-01 | low | Inference | |

| Contradiction | Claims | Status | Scope test | Resolution |
|---|---|---|---|---|
| K-01 | C-01, C-03 | open | release notes vs default-branch changelog | Run an authorized v2.4 export with the network blocked to observe behavior |