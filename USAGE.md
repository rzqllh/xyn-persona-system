# Use XYN

Type the prompt in your agent session with XYN loaded.

| Prompt | What Ritsuka does |
| --- | --- |
| `xyn <task>` | Chooses the tier and specialists. |
| `xyn @<firstname> <task>` | Routes the task to the named specialist and assigns independent QA. |
| `xyn review` | Reviews tracked changes against HEAD with a checker independent of their recorded makers. |
| `xyn status` | Reports recorded runs, evidence and open gates. |

For example, `xyn @kanade Trace the retry path` asks Ritsuka to route to Kanade. Find all handles in the [roster](README.md#3-canonical-21-persona-roster).

Review covers staged and unstaged tracked changes, excluding protected paths. Untracked paths are outside that scope. With missing maker attribution, findings are advisory until provenance is supplied.

Ritsuka announces the tier before dispatch.

- `TIER_1_PATCH` covers a local change within one domain.
- `TIER_2_FEATURE` covers a new feature across domains.
- `TIER_3_RELEASE` covers deployments, breaking changes and core architecture.

Override the task tier with `xyn --tier TIER_2_FEATURE Add CSV export with a settings page`.

Ritsuka can assign one lead and up to two support slots per wave. Each specialist can use one assistant at depth 2 if a support slot is available and the host supports it. Ritsuka assigns an independent checker separately.

`python -m xyn` manages adapter files with `install`, `doctor`, `uninstall` and `list`. See [installation](README.md#portable-installation) and the chosen target's `CAPABILITIES.md`.
