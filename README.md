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
│       └── installers/                  # Guarded deploy, audit, and rollback scripts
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
