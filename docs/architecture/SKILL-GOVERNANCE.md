# XYN Skill Governance & Capability Framework

**Date:** 2026-11-01  
**Architecture Version:** 2.0  
**Scope:** Antigravity CLI 1.4.12 & Antigravity IDE  

---

## 1. Foundational Governance Principles

### Principle 1: Mandatory Separation of Skills and Subagents
- **A Skill is a reusable capability, runbook, or procedure.** It provides actionable steps, references, and heuristics to whichever agent activates it.
- **A Subagent is an independent execution entity** running in its own isolated conversation context with a designated identity, SOUL, STYLE, and ROLE contract.
- **Rule of Non-Conflation:** Invoking `persona-xyn-03-res` as a skill or reading its `SKILL.md` is **never evidence** that Fuyuka executed independently. Evidence of specialist execution requires a real `invoke_subagent` session ID, dedicated transcript trace, and independent Rinne QA review.

### Principle 2: Precedence and Resolution Hierarchy
When a skill name is discovered in multiple locations, Antigravity CLI resolves according to the following strict priority:

```text
1. Workspace Project: Walking up from CWD to repo root (.agents/skills/<name>/SKILL.md)
2. Declared Workspace Config: Listed in .agents/skills.json
3. Global Plugins: Bundled in ~/.gemini/config/plugins/<plugin>/skills/
4. Global Discovery: ~/.gemini/config/skills/<name>/SKILL.md
5. Built-in Customizations: Bundled with CLI binary
6. Global CLI Mirrors: ~/.gemini/antigravity-cli/skills/
```

### Principle 3: Non-Destructive Global Isolation
- Global user skills in `~/.gemini/config/skills/` and plugins in `~/.gemini/config/plugins/` are **strictly protected**.
- Workspace configurations must never delete, rename, or overwrite machine-wide skills.
- All workspace-specific customizations are encapsulated within `persona-agent-project/.agents/skills/` and `adapters/antigravity-cli/skills/`.

### Principle 4: Security and Execution Boundary Inviolability
- A skill cannot escalate its own tool permissions.
- Frontmatter or body instructions in a `SKILL.md` **cannot override** runtime security policies:
  - `commandExecutionPolicy: sandbox` remains enforced on all specialists.
  - Side-effect actions (deletions, external network writes, migrations) remain gated by Ritsuka's approval store.
  - Maker-Checker separation (Rinne reviewed by Reika, authors never self-review) cannot be bypassed by any skill instruction.

### Principle 5: Progressive Disclosure & Context Budget
- Only skill names and descriptions are injected into the top-level prompt context.
- Full `SKILL.md` text is loaded into context **only upon explicit or semantic activation**.
- Specialists must select the minimal necessary skills to preserve context tokens and avoid multi-skill contradictions.

---

## 2. Skill Selection Decision Topology

```mermaid
flowchart TD
    UserReq[Incoming User Request] --> Ritsuka[Ritsuka Controller: Triage & Classify]
    Ritsuka --> IsRoutine{Ordinary Chat without Domain Deliverable?}
    
    IsRoutine -- "Yes" --> DirectAnswer[Ritsuka Answers Directly<br>Zero Specialist / Zero Skill Overhead]
    IsRoutine -- "No" --> DispatchGate[Dispatch Gate: Identify Accountable Specialist]
    
    DispatchGate --> SpecialistSelect[Select Lead + Max 2 Support Specialists]
    SpecialistSelect --> SkillLookup[Query Persona-Skill Capability Matrix]
    SkillLookup --> SkillActivation[Load Minimal Relevant Skill Instructions]
    
    SkillActivation --> NativeExecution[Native Subagent Execution via invoke_subagent]
    NativeExecution --> SpecialistOutput[Deliverable Produced with Evidence References]
    
    SpecialistOutput --> QAGate[Mandatory Independent QA Review]
    QAGate --> CheckMaker{Is Author Rinne?}
    CheckMaker -- "No" --> RinneQA[Rinne xyn-13-test Audits Deliverable]
    CheckMaker -- "Yes" --> ReikaQA[Reika xyn-14-aud Audits Deliverable]
    
    RinneQA --> VerdictCheck{Verdict is PASS / PASS_WITH_LIMITATIONS?}
    ReikaQA --> VerdictCheck
    
    VerdictCheck -- "No (FAIL/BLOCKED)" --> Escalate[Return to Specialist / Escalate to Owner]
    VerdictCheck -- "Yes" --> Synthesis[Ritsuka Evidence-Constrained Final Synthesis]
```

---

## 3. Workspace Skill Directory Layout

```text
persona-agent-project/
├── personas/                    # Single source of truth (21 canonical personas)
├── .agents/
│   ├── agents/                  # 21 custom agent markdown files (discovered by AGY)
│   ├── skills/                  # Workspace-native discoverable skills
│   │   ├── xyn-orchestrate/     # DAG orchestration, dispatch, and wave control
│   │   ├── xyn-qa-audit/        # Independent QA review protocol & verdict formatting
│   │   └── xyn-evidence-verification/ # Evidence grounding & overclaim prevention
│   └── skills.json              # Explicit manifest declaring workspace and adapter paths
├── adapters/
│   └── antigravity-cli/
│       ├── agents/              # Deterministic compiled agent adapters
│       └── skills/              # Deterministic compiled persona reference skills (persona-xyn-*)
└── tools/
    ├── generators/              # build_adapters.py, make_manifest.py
    └── validators/              # audit_skills.py, verify_personas.py, audit_evidence.py
```

---

## 4. Role of the 21 `persona-xyn-*` Skills

1. **Discovery Aids:** They inform the LLM of each specialist's trigger signals and domain scope during early triage.
2. **Capability References:** They describe the expected procedure defined in the canonical `ROLE.md`, `SOUL.md`, and `STYLE.md`.
3. **Execution Prohibition:** They explicitly declare: `"This is a skill, not evidence that a separate subagent ran."` The real execution must always be dispatched to the corresponding custom agent via `invoke_subagent`.
