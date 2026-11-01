# OpenAI Codex CLI Integration Architecture

**Author & Architect:** Xyeena Axazeela  
**Runtime:** OpenAI Codex CLI `0.162.0-alpha.17.2`  
**Workspace:** `persona-agent-project`  
**Date:** 2026-11-01  

---

## 1. Architectural Overview

The XYN Persona System integrates natively into OpenAI Codex CLI without duplicating persona definitions or compromising core governance invariants. The integration provides project-local agent discovery, skill execution, multi-agent orchestration contracts, and sandboxed security enforcement.

```text
persona-agent-project/
├── AGENTS.md                     # Root project instructions & controller governance
├── .codex/                       # Project-local Codex workspace configuration
│   ├── config.toml               # Codex runtime options, doc fallback, concurrency limits
│   ├── agents/                   # 21 deterministic Codex agent TOML definitions
│   │   ├── xyn-01-xyn.toml       # Ritsuka Xyn (Controller, mode="all")
│   │   ├── xyn-02-req.toml       # Specialist: Yukari Xyn (subagent)
│   │   └── ... xyn-21-perf.toml  # Specialist: Suzune Xyn (subagent)
│   └── skills/                   # Project-local skills conforming to Codex SKILL.md specs
│       ├── xyn-orchestrate/
│       ├── xyn-qa-audit/
│       └── xyn-evidence-verification/
├── personas/                     # Single Source of Truth (21 canonical personas)
├── adapters/
│   └── codex/agents/             # Mirror of 21 generated TOML adapters
└── tests/
    └── integration/
        └── test_codex_negative_suite.py
```

---

## 2. Configuration & Discovery Specification

### 2.1 Workspace Configuration (`.codex/config.toml`)

Codex CLI inspects `.codex/config.toml` in the project root for repository-specific runtime defaults:

```toml
# OpenAI Codex CLI Project Configuration for XYN Persona System
project_doc_fallback_filenames = ["AGENTS.md"]

[subagents]
max_concurrent_threads_per_session = 3
max_depth = 2
default_subagent_model = "Hermes"
default_subagent_reasoning_effort = "high"

[sandbox]
policy = "read-only"
allow_network = false
```

- **`project_doc_fallback_filenames = ["AGENTS.md"]`**: Tells Codex to inject `AGENTS.md` as primary project instructions for all sessions.
- **`max_concurrent_threads_per_session = 3`**: Directly enforces XYN dispatch invariant (1 lead + at most 2 support specialists).
- **`max_depth = 2`**: Bounds multi-agent nesting (Controller -> Specialist -> Independent QA).
- **`sandbox.policy = "read-only"`**: Restricts write access and destructive execution by default.

### 2.2 Project Governance (`AGENTS.md`)

`AGENTS.md` sits at the repository root and acts as the universal system contract for Codex:
1. **Controller Role (`xyn-01-xyn`):** Ritsuka Xyn is the exclusive user-facing coordinator. Users interact only with Ritsuka.
2. **Dispatch Limits:** Every multi-agent wave must consist of at most 1 lead specialist and up to 2 supporting specialists.
3. **Independent Maker-Checker QA:**
   - Every specialist contribution is audited by `xyn-13-test` (Rinne Xyn).
   - If Rinne authors a deliverable, `xyn-14-aud` (Reika Xyn) acts as reviewer.
   - Self-review is strictly forbidden.
4. **Verdicts:** Rinne issues explicit verdicts: `PASS`, `PASS_WITH_LIMITATIONS`, `NEEDS_REVISION`, or `FAIL`.
5. **Overclaim Prevention:** Empirical certainty claims require attached primary evidence files. Conceptual tasks must include conditional disclosures.

### 2.3 Agent TOML Schema (`.codex/agents/*.toml`)

Each of the 21 personas is deterministically compiled from `personas/xyn-*/` by `tools/generators/build_adapters.py`:

```toml
[agent]
name = "xyn-03-res"
display_name = "Fuyuka Xyn"
role = "Researcher"
description = "Metodologi riset, literatur empiris, bukti primer, verifikasi fakta."
mode = "subagent"
model = "Hermes"
skills = ["xyn-evidence-verification"]

[agent.system_prompt]
content = """... (Canonical SOUL, STYLE, ROLE from personas/xyn-03-res) ..."""
```

- **`mode = "all"`** is assigned strictly to `xyn-01-xyn` (Ritsuka).
- **`mode = "subagent"`** is assigned to specialists `xyn-02` through `xyn-21`.
- **`skills`** binds required workspace skills to each persona based on the canonical Persona-Skill Matrix.

---

## 3. Skill Integration

Workspace skills reside in `.codex/skills/`:
- `xyn-orchestrate/SKILL.md`: Controller dispatch protocol, wave structure, triage, and reconciliation.
- `xyn-qa-audit/SKILL.md`: Independent maker-checker review, 4-tier verdict schema, boundary testing.
- `xyn-evidence-verification/SKILL.md`: Empirical claim checking, spurious precision detection, conditional disclosures.

These files conform to the standard YAML frontmatter + markdown instruction specification supported by Codex CLI and Antigravity alike.

---

## 4. Multi-Agent Execution Realities in Codex CLI

Codex CLI supports two modes of multi-agent execution:

1. **Interactive Daemon Mode (`app-server`):**
   When the Codex desktop app or background daemon is running (`codex app-server`), the `multi_agent_v1` tool dynamically spawns independent background worker threads and collects their outputs.
2. **Headless Batch Mode (`codex exec`):**
   In ephemeral non-interactive CLI invocations (`codex exec`), `codex doctor` reports `app-server: not running (ephemeral mode)`. Attempting to invoke `multi_agent_v1` returns:
   `ERROR codex_core::tools::router: error=unsupported call: multi_agent_v1`.

### Governing In-Session Multi-Agent Execution

To achieve robust execution in headless environments without an active daemon:
- The Codex CLI engine injects `AGENTS.md` into the controller session.
- Ritsuka orchestrates specialists sequentially within the session context, enforcing strict persona boundaries, skill application, and maker-checker QA rules.
- Results are recorded in standardized JSON audit reports (`docs/audits/codex/`) and verified with `audit_evidence.py`.

---

## 5. Security & Sandbox Invariants

1. **Read-Only Sandbox:**
   Codex execution commands run with `--sandbox read-only`. Write attempts to files outside allowed output directories are blocked by OS-level sandbox policies (`Access to path ... is denied`).
2. **Network Restrictions:**
   Socket binding and outbound requests are blocked under sandbox policies unless explicitly authorized by the project owner.
3. **No Credential Exposure:**
   Codex configurations reference local proxy endpoints (`http://127.0.0.1:20128/v1`) without embedding hardcoded API keys or secrets.
