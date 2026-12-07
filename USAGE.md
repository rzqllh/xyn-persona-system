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

Ritsuka can assign one lead and up to two support slots per wave. Each specialist can use one assistant at depth 2 if a support slot is available and the host supports it. Ritsuka passes the assigned persona's local competency entry and assigns an independent checker separately. Native delegation requires a host that can perform and record it.

`python -m xyn` (or `npx github:rzqllh/xyn-persona-system`) manages adapter files with `install`, `detect`, `list`, `doctor` and `uninstall`. See [installation](README.md#portable-installation) and the chosen target's `CAPABILITIES.md`.

## Universal `npx` installer (Node.js `>=18`)

Install across official AI platforms without a manual Python setup:

```text
npx github:rzqllh/xyn-persona-system                  # Interactive auto-detect & install wizard
npx github:rzqllh/xyn-persona-system --yes            # Install detected platforms (--scope user default; pass --scope project for project cwd)
npx github:rzqllh/xyn-persona-system --all            # Install all conflict-free official targets (--scope user: 8 home targets; --scope project: 5 universal adapters)
npx github:rzqllh/xyn-persona-system detect [--json]  # Strictly detect installed CLIs / non-empty configs
npx github:rzqllh/xyn-persona-system list             # Show all 12 Layer 1 (Native) & Layer 2 (Universal) targets
npx github:rzqllh/xyn-persona-system install -t codex,cursor --scope user [--dry-run] [--force]
npx github:rzqllh/xyn-persona-system install -t single-file --clipboard
npx github:rzqllh/xyn-persona-system doctor [--json]  # Verify SHA-256 hashes, GLOSSARY.md parity, zero PROVISIONAL
npx github:rzqllh/xyn-persona-system uninstall -t cursor --scope project
```

- **Targets (12 official platforms, atomic 21 personas):** Layer 1 native (`codex`, `claude-code`, `gemini-cli`, `antigravity-cli`, `antigravity-ide`, `hermes`) and Layer 2 universal/thin adapters (`agents-md`, `cursor`, `copilot`, `windsurf`, `opencode`, `single-file`).
- **Environment overrides:** Respects `$CODEX_HOME`, `$CLAUDE_CONFIG_DIR`, `$GEMINI_CLI_HOME`, and `$HERMES_HOME` (with Hermes defaulting safely to `$HERMES_HOME` or `~/.hermes` while skipping `.env`, `.env.local`, and `config.yaml`).
- **Protected user configs:** Pre-existing user configs and credentials (`auth.json`, `config.toml`, `settings.json`, `.env`, `.env.local`, `config.yaml`, `oauth_creds.json`, `google_accounts.json`, `jetski-standalone-oauth-token`, `credentials.json`, `.credentials.json`) are never overwritten even when `--force` is passed; instead the bundled reference is written alongside as `<stem>.xyn-example<ext>`.

## Read a local competency

From the XYN checkout root, run:

```text
python -m xyn competency XYN-04
python -m xyn competency XYN-04 visual-review.md
python -m xyn competency XYN-04 --target codex
```

The first command prints the persona's `SKILL.md` from `personas/<profile>/competencies/`. The second prints a named file relative to that entry. The third reads the prebuilt Codex bundle in `dist/codex/`. Use the canonical uppercase ID from the [roster](README.md#3-canonical-21-persona-roster).

To read from an installed target, pass its install scope root and the target name. For a project-scope Codex install, point `--root` to the project directory that contains `.xyn-resources/codex/`.

```text
python /path/to/xyn.py competency XYN-04 visual-review.md --target codex --root /path/to/project
```

The command prints UTF-8 text. Use paths listed by the kit. Missing resources return a nonzero exit code. Supply the relevant files as attachments when the agent session lacks filesystem access. Keep using `xyn @miori <task>` in the agent session to request work through Ritsuka.

## Stage the Hermes gateway plugin

From a source checkout with the Hermes adapter built, run `python -m xyn.hermes_plugin <new-stage-directory>` with Python 3.10 or newer. The stage contains the gateway plugin, its Python modules and data, and the local Hermes competency bundle. Staging requires no running Hermes gateway. The fresh Windows gateway installer uses the same stage. The historical three-file updater lacks support for this layout.

The gateway command and model tool resolve selected Markdown resources from the installed plugin directory. The guarded bridge passes those resources to Hermes direct-profile subprocesses using the existing search-only toolset. The detached package test substitutes Hermes responses and checks resource paths, hashes and missing-resource behavior. Live gateway registration, Telegram transport, model behavior and execution of linked local scripts still require separate host evidence.

## Governance commands

Run these from the project directory. Use `python /path/to/xyn.py` when the XYN checkout is elsewhere. All three commands share the project's `.xyn/governance.db`.

1. `python -m xyn gate route --tier TIER_1_PATCH --task "Fix worker retry"` records a run and returns its `run_id` and review stages.
2. `python -m xyn gate log-evidence --run RUN_ID --cmd "pytest -q" --exit 0 --summary "Worker retry tests passed"` records a completed command and returns an `evidence_id`. Supply the actual exit code. The CLI stores the command text without executing it.
3. `python -m xyn gate check-verdict --run RUN_ID --verdict verdict.json` accepts a JSON object inline or from a file, for example `{"verdict":"PASS","evidence_id":"EVIDENCE_ID"}`. It exits nonzero for a blocked verdict, missing or invalid evidence, or invalid input.

A successful evidence check validates the verdict for that run. Release authorization requires its own approvals.
