# XYN Persona Agent System

Enter these prompts in your agent session after loading XYN.

```text
xyn Fix the retry bug in the worker
xyn @miori Propose a dashboard layout
xyn review
```

Send `xyn status` for progress, evidence, and open gates. See [usage](USAGE.md) for tier overrides and assistant limits.

---

## 1. Overview

Ritsuka (`XYN-01`) receives every request, chooses the tier and needed specialists, and reports the results to the owner. The 20 specialists execute workspace tasks within their domains. Rinne performs independent QA, and Reika audits work authored by Rinne.

Each persona starts with its local XYN-authored competency. Ritsuka passes the assigned specialist's entry with the task. The specialist reads the relevant workflow and resources under the existing scope, permissions, and review rules. Development references are tracked in `upstream/manifest.json`. Core competency loading uses the bundled files and requires no external skill installation.

Eight prebuilt targets provide the XYN prompts, adapter files, and competency bundles. A filesystem-capable host can read the bundle where installed. For a chat-only host, attach the persona's entry and the task-relevant resources alongside the prompt. Consult each target's `CAPABILITIES.md` for host enforcement and the [competency acceptance report](docs/audits/native-competency-acceptance.md) for verification scope.

### Portable installation

#### Quickstart via `npx` (Universal, Zero-Dependency Node.js `>=18`)

Install the atomic 21-persona pack on any supported AI coding platform without cloning the repository first:

```sh
# Interactive platform auto-detection & multi-select wizard
npx github:rzqllh/xyn-persona-system

# Non-interactive install onto auto-detected official platforms (--scope user default; fallback: agents-md)
npx github:rzqllh/xyn-persona-system --yes

# Conflict-free install across all user-home platforms (7) or project universal adapters (5)
npx github:rzqllh/xyn-persona-system --all
npx github:rzqllh/xyn-persona-system --all --scope project

# Explicit target(s), read-only detection, integrity doctor, or clean uninstall
npx github:rzqllh/xyn-persona-system detect
npx github:rzqllh/xyn-persona-system list
npx github:rzqllh/xyn-persona-system install -t codex,cursor,hermes --scope user
npx github:rzqllh/xyn-persona-system install -t cursor,copilot --scope project
npx github:rzqllh/xyn-persona-system doctor
npx github:rzqllh/xyn-persona-system uninstall -t cursor
```

Supported official platforms cover two layers (all 21 personas atomic + `GLOSSARY.md`):
- **Layer 1 (Native Specialized):** `codex`, `claude-code`, `gemini-cli`, `antigravity-cli`, `antigravity-ide`, `hermes`
- **Layer 2 (Universal / Thin Adapters):** `agents-md`, `cursor`, `copilot`, `windsurf`, `opencode`, `single-file`

Pre-existing user configs and credentials (`auth.json`, `config.toml`, `settings.json`, `.env`, `.env.local`, `config.yaml`, `oauth_creds.json`, `google_accounts.json`, `jetski-standalone-oauth-token`, `credentials.json`, `.credentials.json`) are **hard-protected** and never overwritten—even with `--force` (templates are written alongside as `*.xyn-example.*`).

#### Python CLI (`xyn.py`)

Run `python -m xyn list` from the XYN checkout to see the eight native/universal bundles. The Python CLI requires Python 3.10 or newer and uses the standard library. Use `python -m xyn competency XYN-04` to read Miori's entry, or add a resource name to read one file from the kit. See [competency commands](USAGE.md#read-a-local-competency) and [governance commands](USAGE.md#governance-commands). The install example runs `xyn.py` from the destination project while the XYN checkout stays elsewhere.

```sh
python /path/to/xyn.py install --target agents-md --dry-run
python /path/to/xyn.py install --target agents-md
python /path/to/xyn.py doctor
python /path/to/xyn.py uninstall --target agents-md
```

Project scope is the default and uses the current working directory. `--scope user` uses your home directory. Use the same scope for install and uninstall. For a test install with user scope, point your home and app-data environment variables at a sandbox. Run `doctor --scope project` or `doctor --scope user` to examine one scope. By default, `doctor` checks both. `--dry-run` previews the install without writing files.

The installer reads `dist/` next to the XYN CLI. Pass `--dist /path/to/dist` to use a different prebuilt distribution. To install without Python, use the layout below. For every target, copy the hidden `.xyn-resources/<target>/` directory to that same relative path at the install scope root, including the explicit staging root for Hermes. The table describes where the other files go.

| Target | Project-scope destinations | User-scope destinations relative to home |
|---|---|---|
| `single-file` | Copy the target tree as laid out. | Copy the target tree as laid out. |
| `agents-md` | Copy the target tree as laid out. | Copy the target tree as laid out. |
| `codex` | Put `agents/` and `config.toml` in `.codex/` and `skills/` in `.agents/`. Keep `AGENTS.md` and `CAPABILITIES.md` at the root. | Put `skills/` in `.agents/` and all other files in `.codex/`. |
| `antigravity-cli` | Put `agents/` and `skills/` in `.agents/`. Keep `CAPABILITIES.md` at the root. | Same layout relative to home. |
| `antigravity-ide` | Put `rules/`, `skills/`, and `README.md` in `.agents/`. Keep `CAPABILITIES.md` at the root. | Same layout relative to home. |
| `hermes` | Copy the target tree as laid out into the explicit staging destination. | Use an explicit staging destination. |
| `claude-code` | Copy the target tree as laid out. | Put `CLAUDE.md` and `CAPABILITIES.md` in `.claude/`. Copy the other files at their existing relative paths. |
| `gemini-cli` | Put `skills/` in `.gemini/`. Keep `GEMINI.md` and `CAPABILITIES.md` at the root. | Copy the target tree inside `.gemini/`. |

For Hermes, use an explicit staging directory with `--dest` for install, doctor, and uninstall. Choose a staging path outside your live Hermes installation.

```sh
python /path/to/xyn.py install --target hermes --dest ./hermes-staging
python /path/to/xyn.py doctor --dest ./hermes-staging
python /path/to/xyn.py uninstall --target hermes --dest ./hermes-staging
```

The CLI records installed paths and SHA-256 hashes in `.xyn/installed.json` at the scope root. A repeat install with the same files leaves them intact. To overwrite an unmanaged file, pass `--force`. The CLI saves its previous bytes under `.xyn-backup/<timestamp>/` before the overwrite. For a preexisting `AGENTS.md`, `CLAUDE.md`, or `GEMINI.md`, the CLI appends a managed block and removes only that block on uninstall. Uninstall reports and retains edited files.

`doctor` reports installed targets, hash integrity, and capability statuses declared in `CAPABILITIES.md`. Host skill discovery under `.agents/skills`, `.claude/skills`, and `.codex/skills` in the project and user scopes is informational. Competency loading starts with the bundled XYN resources.

---

## 2. Directory Structure

```text
persona-agent-project/
├── package.json                         # Zero-dependency ESM package definition (xyn / xyn-personas)
├── bin/
│   └── xyn.mjs                          # Universal npx CLI entrypoint
├── cli/                                 # Platform detection, Layer 1/2 adapters, Hermes safe-install & TUI
├── pyproject.toml                       # Python project configuration & pytest settings
├── README.md                            # Main project overview & developer documentation
├── USAGE.md                             # Portable & npx installer & competency CLI usage guide
├── xyn.py                               # Python CLI entrypoint wrapper
├── .github/
│   └── workflows/ci.yml                 # Automated CI matrix workflow
├── xyn/                                 # Portable installer, competency reader, gate & dispatch CLI
├── personas/
│   ├── registry.json                    # Canonical 21-persona registry
│   └── <persona>/                       # Canonical persona directories
│       ├── SOUL.md                      # Identity, ethics, authentic voice
│       ├── STYLE.md                     # Linguistic style & Indonesian conventions
│       ├── ROLE.md                      # Domain scope & acceptance criteria
│       ├── PERSONA.json                 # DNA, kanji, kana, semantic signals
│       └── competencies/                # Local entry, procedures, and provenance
├── character_bibles/                    # XYN Academy v1.1.0 Golden Master character bibles
├── core/                                # Consolidated, modular Python core engine
│   ├── routing/                         # Controller routing, prompt builder, JSON repair
│   ├── orchestration/                   # Runner interface, parallel workers, relay, recovery
│   ├── qa/                              # Independent QA, verdict parser, maker-checker
│   ├── governance/                      # Execution modes, approval store, allowlist policies
│   ├── evidence/                        # SQLite ledger, run reports, overclaim detector
│   ├── memory/                          # Simulation memory store
│   ├── privacy/                         # Privacy-B gateway, classifier, Mock/Live Gemini transport
│   ├── simulation/                      # Deterministic simulation helpers
│   ├── social/                          # Intent engine & relationship graph
│   └── world/                           # Headless WorldEngine & room topology
├── apps/
│   └── academy/                         # XYN Living Academy bridge, server, and static UI
├── adapters/                            # Deterministic compiled multi-runtime adapters
│   ├── hermes/                          # Dedicated profiles, extensions, & canonical SOUL docs
│   ├── antigravity-cli/                 # XYN entry and specialist agent files
│   ├── antigravity-ide/                 # Governance rules & subagent mapping
│   └── codex/                           # 21 agent TOML files & config
├── dist/                                # 8-target portable distribution bundles (with GLOSSARY.md)
├── integrations/
│   └── hermes/
│       ├── plugin/xyn-orchestrator/     # Self-contained Hermes user plugin (v0.3.4)
│       ├── installers/                  # Offline evidence auditor
│       └── legacy/                      # Historical PowerShell gateway scripts
├── tools/
│   ├── generators/                      # build_adapters.py, compile_runtime.py, compile_governance.py, make_manifest.py
│   └── validators/                      # verify_personas.py, verify_portable.py, verify_runtime.py, scan_public_release.py
├── tests/
│   ├── unit/                            # Unit tests for core components
│   ├── integration/                     # Integration tests for plugins, pipelines, recovery
│   ├── contract/                        # Parity and multi-runtime contract tests
│   ├── governance/                      # Governance engine & hardening tests
│   └── regression/                      # Regression tests for previously resolved defects
├── docs/
│   ├── GLOSSARY.md                      # Canonical Indonesian/English dev intent disambiguation
│   ├── architecture/                    # SYSTEM-ARCHITECTURE.md
│   ├── decisions/                       # Architecture Decision Records (ADRs)
│   ├── migration/                       # SOURCE-INVENTORY, CONSOLIDATION-MAP, CLEANUP-PLAN
│   ├── audits/                          # ACCEPTANCE-MATRIX.md, RUNTIME-DECISIONS.md, etc.
│   └── handoff/                         # CURRENT.md (latest project milestone handoff)
├── upstream/                            # Pinned upstream reference snapshots & manifest
├── XYN_Upgrade_Execution_Pack_v1.0/     # Historical upgrade pack & OWNER_CANON_21.json
└── manifests/
    └── MANIFEST.json                    # Full SHA-256 integrity manifest
```

---

## 3. Canonical 21-Persona Roster

Prefix a specialist's handle with `@` to request that specialist through Ritsuka.

| Handle | ID | Domain & Role | Primary Semantic Stance |
|---|---|---|---|
| `ritsuka` | `XYN-01` | Main Orchestrator & Controller | Calm, precise coordination; protects owner scope. |
| `yukari` | `XYN-02` | Requirements Analyst | Scrutinizes acceptance criteria & spec ambiguities. |
| `fuyuka` | `XYN-03` | Researcher | Evaluates primary sources; detects unverified claims. |
| `miori` | `XYN-04` | Designer / System Architect | UI/UX hierarchy, wireframes, structural elegance. |
| `kanade` | `XYN-05` | Backend & Data Engineer | Server reliability, pipelines, async workers, performance. |
| `kotone` | `XYN-06` | API Engineer | REST/GraphQL contract stability, payload schemas. |
| `hibiki` | `XYN-07` | Frontend Engineer | Modern web UI, semantic accessibility, responsive design. |
| `tamaki` | `XYN-08` | Database Engineer | Migrations, indexing, query planning, schema integrity. |
| `kotoha` | `XYN-09` | AI / Prompt Engineer | Prompt engineering, evaluations, embedding, RAG tuning. |
| `ritsuko` | `XYN-10` | DevOps & Infrastructure | Containers, CI/CD pipelines, cloud deployment safety. |
| `tsumugi` | `XYN-11` | Integrator | Platform bridges, adapters, protocol interop. |
| `mayu` | `XYN-12` | Debugger | Root-cause analysis, stacktraces, crash isolation. |
| `rinne` | `XYN-13` | Tester & Independent QA | Mandatory independent verification; skeptical of claims. |
| `reika` | `XYN-14` | Auditor | Compliance, security audits, reviews Rinne's work. |
| `sae` | `XYN-15` | Security Reviewer | Auth boundaries, secret handling, attack vectors. |
| `kaname` | `XYN-16` | Release Manager | Semantic versioning, changelogs, rollback plans. |
| `fumika` | `XYN-17` | Documenter | Technical documentation, architecture guides, clarity. |
| `yuzuki` | `XYN-18` | Context Keeper | Compaction synthesis, historical memory continuity. |
| `kiyora` | `XYN-19` | Cleanup / Refactorer | Dead code removal, architectural debt pruning. |
| `ayumi` | `XYN-20` | Mobile Engineer | Android & iOS native/cross-platform development. |
| `suzune` | `XYN-21` | Performance & A11y Reviewer | Latency optimization, memory bounds, WCAG a11y. |

---

## 4. Verification & Testing

### Run Complete Test Suite
```bash
py -3.13 -m pytest
```

### Validate Persona Completeness & Uniqueness
```bash
py -3.13 tools/validators/verify_personas.py
```

### Verify Deterministic Adapter Parity
```bash
py -3.13 tools/generators/build_adapters.py --check
```

### Run Security & Public Release Preflight
```bash
py -3.13 tools/validators/scan_public_release.py
```

### Update SHA-256 Manifest
```bash
py -3.13 tools/generators/make_manifest.py
```

---

## 5. Architectural Invariants

1. **Ritsuka is the sole owner-facing controller.** Each wave has one lead and up to two support slots. A specialist can ask for one assistant at depth 2 when a support slot is available.
2. **Report execution evidence.** Record whether a specialist ran through a native subagent or a dedicated profile. Unsupported dispatch stays unverified.
3. **Mandatory Independent QA:** Rinne reviews specialists; Reika reviews Rinne. Self-review is strictly rejected.
4. **Truth in Evidence:** Final syntheses never claim unverified empirical review of missing raw datasets.
5. **Human Approval:** Destructive side-effects (deploy, merge, delete) require explicit CTO approval and fail closed.
