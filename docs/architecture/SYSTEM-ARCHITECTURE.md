# XYN Persona Agent System — System Architecture

**Version:** 2.0.0  
**Status:** Consolidated  
**Lead Architect:** Xyeena Axazeela  

---

## 1. High-Level Architecture Overview

The XYN Persona Agent System is an enterprise multi-agent cognitive architecture comprising 21 specialized personas orchestrated by a central controller (**Ritsuka Xyn**) with independent quality assurance (**Rinne Xyn**).

```mermaid
flowchart TD
    User["Owner / User Request"] --> Gate["Governance & Security Gate"]
    Gate --> Router["Ritsuka Controller (Routing)"]
    
    subgraph RoutingDecision["Routing Decision"]
        Router -->|Casual / Direct Inquiry| DirectAns["Direct Controller Response"]
        Router -->|Specialist Required| Dispatch["Specialist Dispatch Group<br/>(1 Lead + <=2 Support)"]
    end
    
    subgraph SpecialistExecution["Parallel Execution (DIRECT_PROFILE)"]
        Dispatch --> Spec1["Lead Specialist<br/>(e.g., Fuyuka xyn-03-res)"]
        Dispatch --> Spec2["Support Specialist<br/>(e.g., Yuzuki xyn-18-ctx)"]
    end
    
    Spec1 --> QAJoin["Serialized QA Join"]
    Spec2 --> QAJoin
    
    subgraph IndependentQA["Independent Mandatory QA"]
        QAJoin --> QA["Rinne Independent QA (xyn-13-test)<br/>(or Reika xyn-14-aud if Rinne is Maker)"]
        QA -->|Verdict: PASS / PASS_WITH_LIMITATIONS| Synth["Ritsuka Synthesis Engine"]
        QA -->|Verdict: FAIL / NOT_TESTED with Rationale| Revise["1-Turn Bounded Specialist Revision"]
        Revise --> QA
        QA -->|Verdict: BLOCKED or Persistent FAIL| FailClose["Fail-Closed Blocked State"]
    end
    
    subgraph EvidenceAndOutput["Evidence & Output"]
        Synth --> Overclaim["Evidence Boundary & Overclaim Check"]
        Overclaim --> Ledger["Durable Task Ledger (SQLite WAL)"]
        Overclaim --> Reply["Calm Natural Indonesian Response<br/>+ Verified Attribution Credits"]
    end
```

---

## 2. Layered Subsystems

### 2.1 Canonical Persona Definitions (`personas/`)
Contains the immutable single source of truth for all 21 personas (`xyn-01-xyn` to `xyn-21-perf`):
- `SOUL.md`: Authentic voice, core motivations, ethical boundaries, cognitive stance.
- `STYLE.md`: Linguistic patterns, vocabulary, Indonesian phrasing conventions.
- `ROLE.md`: Professional domain scope, accountability boundaries, acceptance criteria.
- `PERSONA.json`: Identity schema, kana, kanji, DNA inspirations, semantic signals (`first`, `distrust`).
- `registry.json`: Complete canonical roster linking all personas.

### 2.2 Core Engine (`core/`)
- **`core.routing`**: Controller routing logic, prompt builders, domain taxonomy, JSON parser with bounded repair.
- **`core.orchestration`**: Subprocess execution runner, parallel worker pool, parent-mediated relay (`relay.py`), recovery controller (`recovery.py`).
- **`core.qa`**: Independent QA coordinator (`verifier.py`), Markdown-tolerant verdict parser (`verdict.py`), maker-checker separation rules (`maker_checker.py`).
- **`core.governance`**: Execution mode classifications (`NATIVE`, `DIRECT_PROFILE`, `ASSISTED`, `UNAVAILABLE`), persistent CTO approval store (`approval.py`), owner Telegram allowlist policies (`policy.py`).
- **`core.evidence`**: SQLite-backed durable task ledger (`ledger.py`), JSON run report generator (`report.py`), evidence IDs (`EVID-*`), and overclaim detection engine (`overclaim.py`).

### 2.3 Adapters Layer (`adapters/`)
Deterministic compiled representations derived from canonical personas:
- **`hermes/`**: Dedicated CLI profiles (`profiles/xyn-*/`) with merged SOUL, STYLE, and ROLE, plus canonical controller instructions.
- **`antigravity-cli/`**: Procedural skills (`skills/persona-xyn-*/`) and agent definitions (`agents/xyn-*.md`).
- **`antigravity-ide/`**: Antigravity IDE rules (`rules/xyn-governance.md`) and subagent mappings.
- **`codex/`**: Codex agent specifications (`agents/xyn-*.toml`).

### 2.4 Integrations Layer (`integrations/`)
- **`integrations/hermes/plugin/xyn-orchestrator/`**: Fully self-contained Hermes user plugin implementing Telegram `/xyn` commands, owner-only authorization, and bridge dispatch.
- **`integrations/hermes/installers/`**: Guarded PowerShell scripts for deploying, backing up, updating, auditing, and rolling back gateway installations.

---

## 3. Shared Multi-Runtime Invariants

Regardless of whether XYN executes in Hermes Agent, Antigravity CLI, Antigravity IDE, or Codex, the following invariants are enforced:

1. **Ritsuka Coordinates:** Sole controller authority. Ritsuka organizes specialists without pretending to execute their technical roles.
2. **Accountable Domains:** Dispatch groups consist of 1 lead specialist and at most 2 supporting specialists.
3. **Mandatory Independent QA:** Specialist work must be reviewed by Rinne (`xyn-13-test`). If Rinne is the author, Reika (`xyn-14-aud`) reviews. Self-review is strictly rejected.
4. **No Grade Shopping:** If QA issues a rejection with rationale, only the original specialist may produce one revised draft, which is re-reviewed by the original reviewer.
5. **Truth in Evidence:** Final syntheses cannot claim stronger conclusions than verified evidence supports. Hypothetical or conceptual analyses must explicitly disclose limitations.
6. **Owner Authorization:** Human approval cannot be bypassed. Side-effects (deploy, merge, push, delete) require explicit CTO approval and cannot be retried blindly.
7. **Execution Mode Honesty:** Execution modes must be truthfully reported (`DIRECT_PROFILE` for external subprocesses; `NATIVE` only when demonstrated with live runtime proof).
