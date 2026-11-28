# OpenAI Codex CLI Integration Architecture

**Author & Architect:** Xyeena Axazeela

## 1. Phase D Entry and Layout

Ritsuka (`ritsuka`, `XYN-01`) receives all four [XYN prompts](../../USAGE.md). The installed Codex adapter registers 21 profiles and one public skill.

```text
<project>/
├── AGENTS.md
├── CAPABILITIES.md
├── .agents/skills/xyn/SKILL.md
└── .codex/
    ├── config.toml
    └── agents/<runtime-slug>.toml
```

Use a first-name handle in an owner-facing prompt. The [generated registry](../../personas/registry.json) maps it to the profile used for dispatch. Agent files retain the runtime slug. Each generated TOML sets `name`, `description`, and `developer_instructions`.

## 2. Configuration and Dispatch

Project installation writes `sandbox_mode = "workspace-write"` and declares `max_concurrent_threads_per_session = 3` and `max_depth = 2` under `[agents]`. The depth field applies to the V1 runtime. Host config and the active runtime determine enforcement. See the [capability report](../../dist/codex/CAPABILITIES.md) for the per-persona classification.

Ritsuka announces the tier and coordinates one lead and up to two support slots. One assistant per specialist may occupy an available support slot at depth 2. Ritsuka assigns an independent checker with no role in authoring the artifact.

## 3. Skill Integration

The [public skill](../../.agents/skills/xyn/SKILL.md) receives the prompt. [Orchestration](internal/orchestration.md), [independent QA](internal/qa.md), and [evidence verification](internal/evidence.md) are procedures stored outside skill discovery.

---

## 4. November 1 Integration Observations

The rest of this document records the November 1, 2026 integration on Codex CLI `0.162.0-alpha.17.2`.

Codex CLI supports two modes of multi-agent execution:

1. **Interactive Daemon Mode (`app-server`):**
   When the Codex desktop app or background daemon is running (`codex app-server`), the `multi_agent_v1` tool dynamically spawns independent background worker threads and collects their outputs.
2. **Headless Batch Mode (`codex exec`):**
   In ephemeral non-interactive CLI invocations (`codex exec`), `codex doctor` reports `app-server: not running (ephemeral mode)`. Attempting to invoke `multi_agent_v1` returns:
   `ERROR codex_core::tools::router: error=unsupported call: multi_agent_v1`.

### Governing In-Session Multi-Agent Execution

To achieve robust execution in headless environments without an active daemon:
- The Codex CLI engine injects `AGENTS.md` into the controller session.
- The earlier fallback used in-session role reasoning. An in-session result has no native specialist or independent checker trace.
- Results are recorded in standardized JSON audit reports (`docs/audits/codex/`) and verified with `audit_evidence.py`.

---

## 5. Security & Sandbox Invariants

1. **Read-Only Sandbox:**
   Codex execution commands run with `--sandbox read-only`. Write attempts to files outside allowed output directories are blocked by OS-level sandbox policies (`Access to path ... is denied`).
2. **Network Restrictions:**
   Socket binding and outbound requests are blocked under sandbox policies unless explicitly authorized by the project owner.
3. **No Credential Exposure:**
   Codex configurations reference local proxy endpoints (`http://127.0.0.1:20128/v1`) without embedding hardcoded API keys or secrets.
