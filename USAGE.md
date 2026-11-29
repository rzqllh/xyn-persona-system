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

## Governance commands

Run these from the project directory. Use `python /path/to/xyn.py` when the XYN checkout is elsewhere. All three commands share the project's `.xyn/governance.db`.

1. `python -m xyn gate route --tier TIER_1_PATCH --task "Fix worker retry"` records a run and returns its `run_id` and review stages.
2. `python -m xyn gate log-evidence --run RUN_ID --cmd "pytest -q" --exit 0 --summary "Worker retry tests passed"` records a completed command and returns an `evidence_id`. Supply the actual exit code. The CLI stores the command text without executing it.
3. `python -m xyn gate check-verdict --run RUN_ID --verdict verdict.json` accepts a JSON object inline or from a file, for example `{"verdict":"PASS","evidence_id":"EVIDENCE_ID"}`. It exits nonzero for a blocked verdict, missing or invalid evidence, or invalid input.

A successful evidence check validates the verdict for that run. Release authorization requires its own approvals.
