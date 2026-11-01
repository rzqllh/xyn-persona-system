# Antigravity Skills Deduplication & Conflict Analysis

**Audit Date:** 2026-11-01  
**Host Runtime:** Antigravity CLI 1.4.12  
**Target Architecture:** Canonical Workspace + Antigravity IDE  

---

## 1. Conflict Classification Taxonomy

Every analyzed skill relationship is classified into one of six standard categories:

| Classification | Definition | Resolution Rule |
|---|---|---|
| **`DUPLICATED`** | Exact identical content (same SHA-256) installed in multiple discovery paths (e.g., `~/.gemini/config/skills` and `~/.gemini/antigravity-cli/skills`). | Runtime deduplication applies; higher priority discovery layer wins. Global files remain untouched. |
| **`OVERLAPPING`** | Shared intent and similar instructions, but distinct implementations or slight divergence. | Define preferred canonical skill for recurring workflows; document boundaries. |
| **`COMPLEMENTARY`** | Address adjacent concerns in the same domain; work synergistically together. | Allow co-existence; map to appropriate specialist subagents. |
| **`CONFLICTING`** | Contradictory operational instructions, competing state models, or incompatible assertions. | Strict precedence lock; deterministic governance rule overrides skill preference. |
| **`OBSOLETE`** | Superseded by newer platform primitives (e.g. workflows superseded by skills). | Mark deprecated; exclude from active persona skill matrix. |
| **`UNKNOWN`** | Third-party or experimental skill without verified test suite or clear trigger. | Quarantine; do not assign to canonical persona workflows without audit. |

---

## 2. Key Domain Clusters & Conflict Matrix

### 2.1 Testing & QA: `test-driven-development` vs `tdd` vs `xyeena-test` vs `verification-before-completion`

| Skill Name | Source | Classification | Assessment |
|---|---|---|---|
| `test-driven-development` | `superpowers` plugin / CLI | `OVERLAPPING` | Red-Green-Refactor test-first enforcement. Strict cycle discipline. |
| `tdd` | global config / CLI | `DUPLICATED` / `OVERLAPPING` | Shorter, conversational alternative to `test-driven-development`. |
| `xyeena-test` | global config / CLI | `COMPLEMENTARY` | Xyeena-calibrated regression testing and test boundary verification. |
| `verification-before-completion` | `superpowers` plugin / CLI | `COMPLEMENTARY` | Evidence gate requiring test command outputs before completion claims. |

**Preferred Operational Choice:**
- For automated testing & QA (Rinne `xyn-13-test`): **`test-driven-development`** + **`verification-before-completion`**.
- For Xyeena strategic testing: **`xyeena-test`**.

---

### 2.2 Debugging: `systematic-debugging` vs `diagnosing-bugs` vs `xyeena-debug` vs `investigate-first`

| Skill Name | Source | Classification | Assessment |
|---|---|---|---|
| `systematic-debugging` | `superpowers` plugin / CLI | `OVERLAPPING` | Multi-phase root cause isolation with hypothethical proof before patch. |
| `diagnosing-bugs` | global config / CLI | `COMPLEMENTARY` | Targeted hard bugs and performance regressions diagnosis loop. |
| `xyeena-debug` | global config / CLI | `OVERLAPPING` | Evidence-first error tracing tailored to Xyeena operating principles. |
| `investigate-first` | global config / CLI | `COMPLEMENTARY` | Pre-flight diagnostic gate preventing speculative edits. |

**Preferred Operational Choice:**
- For Mayu (`xyn-12-dbg`): **`systematic-debugging`** for general bug fixes; **`investigate-first`** for ambiguous intermittent issues; **`xyeena-debug`** for cross-layer regressions.

---

### 2.3 Code Review: `code-review` vs `xyeena-review` vs `ponytail-review` vs `receiving-code-review`

| Skill Name | Source | Classification | Assessment |
|---|---|---|---|
| `code-review` | global config / CLI | `OVERLAPPING` | Standards and Spec parallel sub-agent review since fixed git ref. |
| `xyeena-review` | global config / CLI | `COMPLEMENTARY` | Independent review before release under Xyeena evidence rules. |
| `ponytail-review` | global config / CLI | `OVERLAPPING` | Ultra-concise, pragmatic review focused on bloat and over-engineering. |
| `receiving-code-review` | `superpowers` plugin / CLI | `COMPLEMENTARY` | Protocol for rigorously accepting/rejecting review feedback without blind compliance. |

**Preferred Operational Choice:**
- For Reika (`xyn-14-aud`): **`code-review`** + **`xyeena-review`**.
- For Rinne (`xyn-13-test`): **`receiving-code-review`** protocol when responding to challenge findings.

---

### 2.4 Planning & Execution: `writing-plans` vs `xyeena-plan` vs `executing-plans` vs `subagent-driven-development`

| Skill Name | Source | Classification | Assessment |
|---|---|---|---|
| `writing-plans` | `superpowers` plugin / CLI | `OVERLAPPING` | Multi-step task plan creation with bite-sized tasks. |
| `xyeena-plan` | global config / CLI | `OVERLAPPING` | Executable plan generation for cross-file dependency-sensitive tasks. |
| `executing-plans` | `superpowers` plugin / CLI | `COMPLEMENTARY` | Inline step execution by the controller. |
| `subagent-driven-development` | `superpowers` plugin / CLI | `COMPLEMENTARY` | Task delegation to subagents with independent review per step. |

**Preferred Operational Choice:**
- For Ritsuka (`xyn-01-xyn`): **`xyeena-plan`** for architectural phase breakdown; **`subagent-driven-development`** for multi-worker waves.

---

### 2.5 Orchestration: `xyeena-orchestrate` vs `dispatching-parallel-agents` vs `sub-agents`

| Skill Name | Source | Classification | Assessment |
|---|---|---|---|
| `xyeena-orchestrate` | global config / CLI | `COMPLEMENTARY` | Manager-controlled DAG topology, typed messages, independent QA gate. |
| `dispatching-parallel-agents` | `superpowers` plugin / CLI | `COMPLEMENTARY` | Concurrency rules for 2+ independent tasks without shared writes. |
| `sub-agents` | `runner` plugin | `COMPLEMENTARY` | Execution helper for agent definitions. |

**Preferred Operational Choice:**
- For Ritsuka (`xyn-01-xyn`): **`xyeena-orchestrate`** as master governor DAG; **`dispatching-parallel-agents`** for wave concurrency limit ($\le 3$ workers).

---

### 2.6 Output Quality: `antislop` vs `no-ai-slop` vs `xyeena-writing`

| Skill Name | Source | Classification | Assessment |
|---|---|---|---|
| `antislop` (suite) | `antislop` plugin / global / CLI | `COMPLEMENTARY` | Multi-part anti-slop rules (core, code, copywriting, human, layoutmobile, ui). |
| `no-ai-slop` | global config | `DUPLICATED` / `OVERLAPPING` | Generic AI text filter superseded by comprehensive `antislop` suite. |
| `xyeena-writing` | global config / CLI | `COMPLEMENTARY` | Specific, human, concise, and evidence-grounded copy for Xyeena persona. |

**Preferred Operational Choice:**
- For Fumika (`xyn-17-doc`) and Ritsuka (`xyn-01-xyn`): **`antislop-copywriting`** + **`xyeena-writing`**.

---

### 2.7 Canonical Persona Skills: `persona-xyn-*` (21 Skills)

| Skill Set | Source Locations | Classification | Resolution & Role |
|---|---|---|---|
| `persona-xyn-01-xyn` ... `persona-xyn-21-perf` | `adapters/antigravity-cli/skills/` (workspace), `~/.gemini/config/skills/`, `~/.gemini/antigravity-cli/skills/` | `DUPLICATED` | **Reference/Discovery Skills Only.** These skills serve as progressive disclosure aids for persona criteria. They **must never be conflated with live subagent execution**; live subagent execution is owned exclusively by `.agents/agents/xyn-*.md` via `invoke_subagent`. |

---

## 3. Precedence & Shadowing Rules

When duplicate skill names exist across multiple layers, Antigravity CLI enforces the following precedence hierarchy:

```text
[Highest Priority]
1. Workspace (.agents/skills/<name>/SKILL.md or explicitly declared in .agents/skills.json)
2. Declared Plugin Configs (e.g. superpowers, antislop)
3. Global User Configuration (~/.gemini/config/skills/)
4. Platform Built-in Skills (builtin/skills/)
5. CLI Mirror (~/.gemini/antigravity-cli/skills/)
[Lowest Priority]
```

**Safety Principle:** No user global skills are modified, deleted, or shadowed destructively. The workspace maintains its own canonical layer without mutating machine-wide configuration.
