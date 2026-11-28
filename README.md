# XYN Persona Agent System

**Consolidated Enterprise Multi-Agent Cognitive Architecture**  
*One canonical source of truth, 21 specialized personas, multi-runtime adapters, and verifiable evidence ledger.*

---

## 1. Overview

The XYN Persona Agent System is a structured pair-programming and specialist agent ecosystem. Rather than an unconstrained agent mesh, XYN operates as a manager-controlled DAG:
- **Ritsuka Xyn (`xyn-01-xyn`)** acts as the central controller, owning topology, task decomposition, specialist routing, and final synthesis.
- **20 Domain Specialists (`xyn-02` to `xyn-21`)** execute concrete, domain-bounded deliverables under real direct profiles.
- **Rinne Xyn (`xyn-13-test`)** conducts mandatory, independent quality assurance on all specialist deliverables before any final synthesis can proceed. (Reika Xyn `xyn-14-aud` reviews deliverables authored by Rinne).
- **Multi-Runtime Adapters** deterministically compile canonical personas into native targets for **Hermes Agent**, **Antigravity CLI**, **Antigravity IDE**, and **Codex**.

### Portable installation

Run `python -m xyn list` from the XYN checkout to see the eight targets. The module and `xyn.py` expose the same four commands. The example uses `xyn.py` from the destination project so the checkout can stay elsewhere. It requires Python 3.10 or newer and uses the standard library.

```sh
python /path/to/xyn.py install --target agents-md --dry-run
python /path/to/xyn.py install --target agents-md
python /path/to/xyn.py doctor
python /path/to/xyn.py uninstall --target agents-md
```

Project scope is the default and uses the current working directory. `--scope user` uses your home directory. Use the same scope for install and uninstall. For a test install with user scope, point your home and app-data environment variables at a sandbox. Run `doctor --scope project` or `doctor --scope user` to examine one scope. By default, `doctor` checks both. `--dry-run` previews the install without writing files.

The installer reads `dist/` next to the XYN CLI. Pass `--dist /path/to/dist` to use a different prebuilt distribution. To install without Python, copy the contents of `dist/<target>/` to the locations below. For a fresh destination, the copied adapter files have the same bytes as the CLI's installed adapter files.

| Target | Project-scope destinations | User-scope destinations relative to home |
|---|---|---|
| `single-file` | Copy the target tree as laid out. | Copy the target tree as laid out. |
| `agents-md` | Copy the target tree as laid out. | Copy the target tree as laid out. |
| `codex` | Put `agents/` and `config.toml` in `.codex/`. Keep `AGENTS.md` and `CAPABILITIES.md` at the root. | Copy the target tree inside `.codex/`. |
| `antigravity-cli` | Put `agents/` and `skills/` in `.agents/`. Keep `CAPABILITIES.md` at the root. | Same layout relative to home. |
| `antigravity-ide` | Put `rules/` and `README.md` in `.agents/`. Keep `CAPABILITIES.md` at the root. | Same layout relative to home. |
| `hermes` | Copy the target tree as laid out into the explicit staging destination. | Use an explicit staging destination. |
| `claude-code` | Copy the target tree as laid out. | Put `CLAUDE.md` and `CAPABILITIES.md` in `.claude/`. Copy the other files at their existing relative paths. |
| `gemini-cli` | Copy the target tree as laid out. | Copy the target tree inside `.gemini/`. |

For Hermes, use an explicit staging directory with `--dest` for install, doctor, and uninstall. Choose a staging path outside your live Hermes installation.

```sh
python /path/to/xyn.py install --target hermes --dest ./hermes-staging
python /path/to/xyn.py doctor --dest ./hermes-staging
python /path/to/xyn.py uninstall --target hermes --dest ./hermes-staging
```

The CLI records installed paths and SHA-256 hashes in `.xyn/installed.json` at the scope root. A repeat install with the same files leaves them intact. To overwrite an unmanaged file, pass `--force`. The CLI saves its previous bytes under `.xyn-backup/<timestamp>/` before the overwrite. For a preexisting `AGENTS.md`, `CLAUDE.md`, or `GEMINI.md`, the CLI appends a managed block and removes only that block on uninstall. Uninstall reports and retains edited files.

`doctor` reports installed targets, hash integrity, and the capability statuses declared in `CAPABILITIES.md`. It detects external Layer 1 skills under `.agents/skills`, `.claude/skills`, and `.codex/skills` in the project and user scopes. When an external skill is unavailable, XYN uses the corresponding Layer 2 rubric. A missing external skill leaves doctor successful.

---

## 2. Directory Structure

```text
persona-agent-project/
├── pyproject.toml                       # Python project configuration & pytest settings
├── README.md                            # Main project overview & developer documentation
├── .github/
│   └── workflows/ci.yml                 # Automated CI matrix workflow
├── personas/
│   ├── registry.json                    # Canonical 21-persona registry
│   └── xyn-*/                           # All 21 canonical personas
│       ├── SOUL.md                      # Identity, ethics, authentic voice
│       ├── STYLE.md                     # Linguistic style & Indonesian conventions
│       ├── ROLE.md                      # Domain scope & acceptance criteria
│       └── PERSONA.json                 # DNA, kanji, kana, semantic signals
├── core/                                # Consolidated, modular Python core engine
│   ├── routing/                         # Controller routing, prompt builder, JSON repair
│   ├── orchestration/                   # Runner interface, parallel workers, relay, recovery
│   ├── qa/                              # Independent QA, verdict parser, maker-checker
│   ├── governance/                      # Execution modes, approval store, allowlist policies
│   └── evidence/                        # SQLite ledger, run reports, overclaim detector
├── adapters/                            # Deterministic compiled multi-runtime adapters
│   ├── hermes/                          # Dedicated profiles & canonical SOUL docs
│   ├── antigravity-cli/                 # 21 skills & 21 agent markdown files
│   ├── antigravity-ide/                 # Governance rules & subagent mapping
│   └── codex/                           # 21 agent TOML files
├── integrations/
│   └── hermes/
│       ├── plugin/xyn-orchestrator/     # Self-contained Hermes user plugin (v0.3.4)
│       ├── installers/                  # Offline evidence auditor
│       └── legacy/                      # Historical PowerShell gateway scripts
├── tools/
│   ├── generators/                      # build_adapters.py, make_manifest.py
│   └── validators/                      # verify_personas.py, audit_evidence.py, scan_public_release.py
├── tests/
│   ├── unit/                            # Unit tests for core components
│   ├── integration/                     # Integration tests for plugins, pipelines, recovery
│   ├── contract/                        # Parity and multi-runtime contract tests
│   └── regression/                      # Regression tests for previously resolved defects
├── docs/
│   ├── architecture/                    # SYSTEM-ARCHITECTURE.md
│   ├── decisions/                       # Architecture Decision Records (ADRs)
│   ├── migration/                       # SOURCE-INVENTORY, CONSOLIDATION-MAP, CLEANUP-PLAN
│   ├── audits/                          # ACCEPTANCE-MATRIX.md
│   └── handoff/                         # CURRENT.md (latest project milestone handoff)
└── manifests/
    └── MANIFEST.json                    # Full SHA-256 integrity manifest
```

---

## 3. Canonical 21-Persona Roster

| Profile | Name | Domain & Role | Primary Semantic Stance |
|---|---|---|---|
| `xyn-01-xyn` | Ritsuka Xyn | Main Orchestrator & Controller | Calm, precise coordination; protects owner scope. |
| `xyn-02-req` | Yukari Xyn | Requirements Analyst | Scrutinizes acceptance criteria & spec ambiguities. |
| `xyn-03-res` | Fuyuka Xyn | Researcher | Evaluates primary sources; detects unverified claims. |
| `xyn-04-des` | Miori Xyn | Designer / System Architect | UI/UX hierarchy, wireframes, structural elegance. |
| `xyn-05-be` | Kanade Xyn | Backend & Data Engineer | Server reliability, pipelines, async workers, performance. |
| `xyn-06-api` | Kotone Xyn | API Engineer | REST/GraphQL contract stability, payload schemas. |
| `xyn-07-fe` | Hibiki Xyn | Frontend Engineer | Modern web UI, semantic accessibility, responsive design. |
| `xyn-08-db` | Tamaki Xyn | Database Engineer | Migrations, indexing, query planning, schema integrity. |
| `xyn-09-ai` | Kotoha Xyn | AI / Prompt Engineer | Prompt engineering, evaluations, embedding, RAG tuning. |
| `xyn-10-devops`| Ritsuko Xyn | DevOps & Infrastructure | Containers, CI/CD pipelines, cloud deployment safety. |
| `xyn-11-int` | Tsumugi Xyn | Integrator | Platform bridges, adapters, protocol interop. |
| `xyn-12-dbg` | Mayu Xyn | Debugger | Root-cause analysis, stacktraces, crash isolation. |
| `xyn-13-test`| Rinne Xyn | Tester & Independent QA | Mandatory independent verification; skeptical of claims. |
| `xyn-14-aud` | Reika Xyn | Auditor | Compliance, security audits, reviews Rinne's work. |
| `xyn-15-sec` | Sae Xyn | Security Reviewer | Auth boundaries, secret handling, attack vectors. |
| `xyn-16-rel` | Kaname Xyn | Release Manager | Semantic versioning, changelogs, rollback plans. |
| `xyn-17-doc` | Fumika Xyn | Documenter | Technical documentation, architecture guides, clarity. |
| `xyn-18-ctx` | Yuzuki Xyn | Context Keeper | Compaction synthesis, historical memory continuity. |
| `xyn-19-clean`| Kiyora Xyn | Cleanup / Refactorer | Dead code removal, architectural debt pruning. |
| `xyn-20-mob` | Ayumi Xyn | Mobile Engineer | Android & iOS native/cross-platform development. |
| `xyn-21-perf`| Suzune Xyn | Performance & A11y Reviewer | Latency optimization, memory bounds, WCAG a11y. |

---

## 4. Verification & Testing

### Run Complete Test Suite
```bash
py -3.13 -m pytest
```
*Current test status: 133 passed, 1 skipped (0 failures).*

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

1. **Ritsuka is the Sole Controller:** Specialists do not form ad-hoc meshes.
2. **Real Specialist Execution:** Specialist tasks are executed under genuine dedicated profiles (`-p xyn-*`).
3. **Mandatory Independent QA:** Rinne reviews specialists; Reika reviews Rinne. Self-review is strictly rejected.
4. **Truth in Evidence:** Final syntheses never claim unverified empirical review of missing raw datasets.
5. **Human Approval:** Destructive side-effects (deploy, merge, delete) require explicit CTO approval and fail closed.
