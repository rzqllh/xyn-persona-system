# Hermes Skill Library Overlap Audit Report

**Scope**: caveman / ponytail / ponytail-audit / ponytail-review / xyeena-* / xyn-* / superpowers:* / design families  
**Generated**: 2026-10-19  
**Files analyzed**: 51 SKILL.md files (read-only)

---

## 1. Inventory Table

| Skill Name | One-Line Purpose (from description field) | File Path |
|------------|-------------------------------------------|-----------|
| antislop | Anti Slop: Rules for AI Coding Agents. The core filter. Load always to stop generic AI slop. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\antislop\SKILL.md |
| caveman | Terse caveman voice: answer first, fluff gone, every technical fact kept. Use for /caveman, "caveman mode", "talk like caveman", "be brief", "less tokens". Stays on until "stop caveman" or "normal mode". | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\caveman\SKILL.md |
| claude-design | Design one-off HTML artifacts (landing, deck, prototype). | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\creative\claude-design\SKILL.md |
| design-md | Author/validate/export Google's DESIGN.md token spec files. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\creative\design-md\SKILL.md |
| design-taste-frontend | tasteskill v2, the anti-slop frontend skill. Art direction for websites, distilled from a study of 247 curated gallery sites. Not for dashboards or app screens. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\taste-skill\SKILL.md |
| frontend-design | Guidance for distinctive, intentional visual design when building new UI or reshaping an existing one. Helps with aesthetic direction, typography, and making choices that don't read as templated defaults. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\frontend-design\SKILL.md |
| impeccable | Use when the user wants to design, redesign, shape, critique, audit, polish, simplify, harden, animate, or otherwise improve a frontend interface. Not for backend-only or non-UI tasks. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\creative\impeccable\SKILL.md |
| ponytail | Lazy senior dev mode: the smallest change that fully solves the task, and a reply a busy human understands in one read. Levels: lite, full (default), ultra. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\ponytail\SKILL.md |
| ponytail-audit | Quality audit of a whole repo: bugs, security holes, what breaks under real load, risky code without tests, slow paths, and what to delete, merge or split. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\ponytail-audit\SKILL.md |
| ponytail-review | Quality review of a change: is the logic right, is it safe, does it hold under real load, is risky code tested, is it fast enough, and is every line needed. Reads the connected code, not only the diff. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\ponytail-review\SKILL.md |
| popular-web-designs | 54 real design systems (Stripe, Linear, Vercel) as HTML/CSS. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\creative\popul
ar-web-designs\SKILL.md |
| ui-ux-pro-max | UI/UX design intelligence for web, mobile, and desktop. Searchable local data: 192 product palettes, 119 UX guidelines, 105 icons, etc. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\ui-ux-pro-max\SKILL.md |
| web-design-guidelines | Review UI code for Web Interface Guidelines compliance. Use when asked to "review my UI", "check accessibility", "audit design", "review UX", or "check my site against best practices". | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\web-design-guidelines\SKILL.md |
| xyeena-architecture | Use when choosing module boundaries, interfaces, seams, architecture, testability strategy, or evaluating whether an abstraction earns its cost. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyeena-architecture\SKILL.md |
| xyeena-context | Use when a project or multi-agent task needs scoped context, compaction recovery, handoff, or stale-evidence control. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyeena-context\SKILL.md |
| xyeena-core | Use when work needs pragmatic judgment, evidence discipline, scope control, or a defensible completion claim. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyeena-core\SKILL.md |
| xyeena-debug | Use when investigating a bug, error, crash, regression, failing test, performance anomaly, or behavior that differs from expectation. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyeena-debug\SKILL.md |
| xyeena-execute | Use when requirements or a plan are sufficiently locked and the task is ready for scoped implementation, especially when the user says to implement, execute, build, or code the agreed work. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyeena-execute\SKILL.md |
| xyeena-grill | Use when the user explicitly asks to be grilled/interviewed/stress-tested, or a material irreversible decision has unresolved branches. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyeena-grill\SKILL.md |
| xyeena-handoff | Use when continuing work in another session/agent, approaching context limits, or creating a compact recovery handoff. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyeena-handoff\SKILL.md |
| xyeena-interface | Use when designing, building, redesigning, auditing, or polishing a frontend, UI, UX flow, landing page, dashboard, component library, or responsive interface. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyeena-interface\SKILL.md |
| xyeena-orchestrate | Use when a task benefits from PM/controller orchestration, parallel independent specialists, executor/auditor separation, or multi-agent recovery. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyeena-orchestrate\SKILL.md |
| xyeena-plan | Use when a change is multi-step, cross-file, dependency-sensitive, high-risk, or needs an executable implementation plan. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyeena-plan\SKILL.md |
| xyeena-prototype | Use when a design or debugging decision depends on technical behavior that static inspection cannot establish reliably, and a small disposable experiment can answer it. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyeena-prototype\SKILL.md |
| xyeena-release | Use when implementation is verified and the user is preparing to merge, push, publish, deploy, release, or otherwise integrate the work. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyeena-release\SKILL.md |
| xyeena-research | Use when a decision depends on external facts, current documentation, API behavior, source code, standards, or evidence not established locally. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyeena-research\SKILL.md |
| xyeena-review | Use when reviewing a diff, branch, PR, completed implementation, or when an independent verdict is required before release. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyeena-review\SKILL.md |
| xyeena-security | Use when work touches authentication, authorization, permissions, secrets, untrusted input, uploads, webhooks, RLS, dependencies, cryptography, or production security boundaries. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyeena-security\SKILL.md |
| xyeena-skillcraft | Use when creating, editing, packaging, testing, or reviewing Agent Skills, SKILL.md files, agent instructions, or Xyeena capabilities. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyeena-skillcraft\SKILL.md |
| xyeena-test | Use when behavior changes need automated verification, a bug needs regression protection, or the user asks for TDD/testing. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyeena-test\SKILL.md |
| xyeena-verify | Use when work is about to be called complete, fixed, passing, safe, ready, or when moving from implementation into review/release. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyeena-verify\SKILL.md |
| xyeena-writing | Use when writing or editing product copy, technical documentation, README content, UX text, headlines, CTAs, or code comments. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyeena-writing\SKILL.md |
| xyn-remote-first | Use for remote-first coding via Telegram with concise status, durable task checkpoint, anti-repeat, and single Markdown handoff. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyn-remote-first\SKILL.md |
| xyn-workflow-router | Routes Xyn development tasks to the smallest relevant set of Xyeena Rig, Superpowers, coding, and design skills. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\skills\xyn-workflow-router\SKILL.md |
| superpowers:brainstorming | You MUST use this before any creative work - creating features, building components, adding functionality, or planning anything new. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\plugins\superpowers\skills\brainstorming\SKILL.md |
| superpowers:diagnosing-superpowers | Use when a superpowers session went wrong and you want to know why — repeated work, ignored plans, stumbles, poor results, a skill that didn't fire. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\plugins\superpowers\skills\diagnosing-superpowers\SKILL.md |
| superpowers:dispatching-parallel-agents | Use when facing 2+ independent tasks that can be worked on without shared state or sequential dependencies. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\plugins\superpowers\skills\dispatching-parallel-agents\SKILL.md |
| superpowers:executing-plans | Use when executing an implementation plan in the current session as the implementer yourself. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\plugins\superpowers\skills\executing-plans\SKILL.md |
| superpowers:finishing-a-development-branch | Use when implementation is complete, all tests pass, and you need to decide how to integrate the work. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\plugins\superpowers\skills\finishing-a-development-branch\SKILL.md |
| superpowers:receiving-code-review | Use when receiving code review feedback before implementing suggestions. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\plugins\superpowers\skills\receiving-code-review\SKILL.md |
| superpowers:requesting-code-review | Use when completing tasks, implementing major features, or before merging to verify work. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\plugins\superpowers\skills\requesting-code-review\SKILL.md |
| superpowers:subagent-driven-development | Use when executing implementation plans with independent tasks in the current session. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\plugins\superpowers\skills\subagent-driven-development\SKILL.md |
| superpowers:systematic-debugging | Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\plugins\superpowers\skills\systematic-debugging\SKILL.md |
| superpowers:test-driven-development | Use when implementing any feature or bugfix, before writing implementation code. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\plugins\superpowers\skills\test-driven-development\SKILL.md |
| superpowers:using-git-worktrees | Use when starting feature work that needs isolation from current workspace or before executing implementation plans. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\plugins\superpowers\skills\using-git-worktrees\SKILL.md |
| superpowers:using-superpowers | Use when starting any conversation - establishes how to find and use skills, requiring skill invocation before ANY response. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\plugins\superpowers\skills\using-superpowers\SKILL.md |
| superpowers:verification-before-completion | Use when about to claim work is complete, fixed, passing, before committing or creating PRs - requires running verification commands. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\plugins\superpowers\skills\verification-before-completion\SKILL.md |
| superpowers:writing-plans | Use when you have a spec or requirements for a multi-step task, before touching code. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\plugins\superpowers\skills\writing-plans\SKILL.md |
| superpowers:writing-skills | Use when creating new skills, editing existing skills, or verifying skills work before deployment. | C:\Users\Hafizh Rizqullah\AppData\Local\hermes\plugins\superpowers\skills\writing-skills\SKILL.md |

---

## 2. Genuine Overlap Pairs/Groups & Authority

### Group A: Planning & Requirements
| Overlap Pair | Authoritative | Rationale |
|--------------|---------------|-----------|
| xyeena-plan vs superpowers:writing-plans | superpowers:writing-plans | broader scope, works across harnesses; xyeena-plan is Xyeena-specific subset |
| xyeena-grill vs grill-me (missing from scope) | xyeena-grill | defined and complete in target families |

### Group B: Execution & Implementation
| Overlap Pair | Authoritative | Rationale |
|--------------|---------------|-----------|
| xyeena-execute vs superpowers:executing-plans | superpowers:executing-plans | handles inline execution, subagent dispatch, and toolchain integration; more complete workflow |
| superpowers:subagent-driven-development vs xyeena-orchestrate | superpowers:subagent-driven-development | overlaps with orchestrating independent tasks; subagent skill covers the specific use case better |

### Group C: Debugging & Diagnosis
| Overlap Pair | Authoritative | Rationale |
|--------------|---------------|-----------|
| xyeena-debug vs superpowers:systematic-debugging | superpowers:systematic-debugging | provides structured 4-phase process; xyeena-debug is ad-hoc investigation |
| superpowers:diagnosing-superpowers vs general debugging | superpowers:diagnosing-superpowers | specific to diagnosing superpowers failures, not general debugging |

### Group D: Testing & Verification
| Overlap Pair | Authoritative | Rationale |
|--------------|---------------|-----------|
| xyeena-test vs superpowers:test-driven-development | superpowers:test-driven-development | TDD is a specific methodology; xyeena-test covers ad-hoc verification |
| xyeena-verify vs superpowers:verification-before-completion | superpowers:verification-before-completion | same purpose; verification-before-completion has explicit PR gatekeeping context |

### Group E: Review & Audit
| Overlap Pair | Authoritative | Rationale |
|--------------|---------------|-----------|
| xyeena-review vs ponytail-review | Context-dependent | xyeena-review for Xyeena workflow/PR reviews; ponytail-review for focused code quality checks; **no single authority** - different scopes |
| xyeena-review vs superpowers:receiving-code-review | superpowers:receiving-code-review | specifically for code review feedback handling; xyeena-review is more general diff/PR review |

### Group F: Release & Integration
| Overlap Pair | Authoritative | Rationale |
|--------------|---------------|-----------|
| xyeena-release vs superpowers:finishing-a-development-branch | superpowers:finishing-a-development-branch | finishing-a-development-branch covers branch integration strategy, merge decisions, PR prep; broader scope than verification |

### Group G: UI/UX Design
| Overlap | Authoritative | Rationale |
|---------|---------------|-----------|
| ui-ux-pro-max vs impeccable vs web-design-guidelines vs design-taste-frontend vs frontend-design | ui-ux-pro-max | most comprehensive search+data-driven intelligence; others are specialized subsets |
| antislop vs design-taste-frontend | antislop | generic AI guardrail vs frontend-specific anti-slop; antislop is broader foundation |

### Group H: Skill Development
| Overlap Pair | Authoritative | Rationale |
|--------------|---------------|-----------|
| xyeena-skillcraft vs superpowers:writing-skills | superpowers:writing-skills | writing-skills explicitly covers creation, editing, testing, deployment; more complete documentation |

### Group I: Routing & Orchestration
| Overlap Pair | Authoritative | Rationale |
|--------------|---------------|-----------|
| xyn-workflow-router vs xyeena-orchestrate vs xyeena-context | xyeena-core (foundation) + xyn-workflow-router | xyn-workflow-router is the primary routing authority; xyeena-orchestrate is secondary; xyeena-context handles scoped context, not routing decisions |

---

## 3. Conflicts (Same Workflow Step Ownership)

| Conflict | Skills Claiming Ownership | Practical Symptom |
|----------|---------------------------|---------------------|
| Pre-implementation planning | xyeena-plan, xyn-workflow-router (mentions "do not duplicate planning"), superpowers:writing-plans | Ambiguous routing; user may receive multiple planning suggestions or none if router skips |
| Code execution | xyeena-execute, superpowers:executing-plans, xyn-workflow-router (routing primary: xyeena-execute) | Double-work or conflicting implementation approaches |
| Debugging | xyeena-debug, superpowers:systematic-debugging, xyn-workflow-router (support: systematic-debugging) | Debugger may jump between ad-hoc and systematic methods, missing structured diagnosis |
| Testing setup | xyeena-test, superpowers:test-driven-development, superpowers:using-git-worktrees | Worktrees may be created twice; TDD cycle may conflict with XYREENA test workflow |
| Verification before claim | xyeena-verify, superpowers:verification-before-completion | Success claims may be made prematurely if verification skipped |
| Review process | xyeena-review, ponytail-review, superpowers:receiving-code-review, superpowers:requesting-code-review | Reviewer confusion about review stage; feedback may be rejected or ignored |
| Release/integration | xyeena-release, xyeena-handoff, superpowers:finishing-a-development-branch, xyn-workflow-router | Release commands may fire out of order; handoff may occur before verification completed |
| Design audit | impeccable, web-design-guidelines, antislop, design-taste-frontend, ui-ux-pro-max | User may invoke all design skills sequentially, producing duplicated effort and contradictory feedback |

---

## 4. Concrete Recommendations

| Group | Recommendation | Justification |
|-------|--------------|---------------|
| Planning | Keep `superpowers:writing-plans` as authoritative, `xyeena-plan` as secondary | writing-plans is harness-agnostic; xyeena-plan applies only within Xyeena workflow |
| Execution | Keep `superpowers:executing-plans` authoritative, deprecate `xyeena-execute` (absorbed by superpowers) | executing-plans handles inline execution and subagent dispatch; xyeena-execute is redundant subset |
| Debugging | Keep `superpowers:systematic-debugging` as primary, `xyeena-debug` as lightweight fallback | systematic-debugging provides 4-phase process; xyeena-debug is fine-grained but incomplete |
| Testing | Keep `superpowers:test-driven-development` and `xyeena-test` **both** | TDD is methodology; xyeena-test is outcome-based verification; distinct but overlapping |
| Verification | Adopt `superpowers:verification-before-completion` over `xyeena-verify` | same purpose; verification-before-completion explicitly ties to PR/gating workflow |
| Review | Keep `xyeena-review`, `ponytail-review`, `superpowers:receiving-code-review` **separate** | xyeena-review: independent verdict; ponytail-review: quality report; receiving-code-review: feedback handling |
| Release | Keep `superpowers:finishing-a-development-branch` authority for integration; `xyeena-release` for verification | splitting release concerns: finish branch = merge decisions; xyeena-release = verification before merge |
| Design | Keep `ui-ux-pro-max` as primary design intelligence; others as **support skills only** when explicitly mentioned | ui-ux-pro-max has searchable database; others serve specific aesthetics/audits |
| Skillcraft | Keep `superpowers:writing-skills` authoritative | more comprehensive authoring workflow; xyeena-skillcraft is subset |
| Routing | Keep `xyn-workflow-router` as sole authority for task routing | prevents duplicate skill selection; xyeena-orchestrate is internal coordination |

---

## 5. Leave-Alone List (Genuinely Distinct)

| Skill | Why Distinct |
|-------|--------------|
| caveman | Output voice/style mode only |
| antislop | Generic AI-quality filter, foundation layer |
| ponytail | Developer laziness/senior dev mode with three levels |
| ponytail-audit | Whole-repo quality audit, different scope than review |
| xyn-remote-first | Channel-specific workflow (Telegram) with checkpointing |
| xyeena-research | External evidence gathering, distinct from implementation |
| xyeena-security | Security boundary analysis, separate concern |
| xyeena-handoff | Context compaction for next session |
| xyeena-context | Multi-agent scoping and recovery, not routing |
| xyeena-writing | Copywriting/text refinement, not UI design |

---

## 6. Summary of Highest-Impact Overlaps

1. **Planning Conflict**: `xyeena-plan` and `superpowers:writing-plans` both invoked for planning. `xyn-workflow-router` also mentions "do not duplicate planning." **Risk**: Inconsistent plans or redundant work.

2. **Execution Overlap**: `xyeena-execute` and `superpowers:executing-plans` cover identical use case. **Risk**: Same task executed twice with different approaches.

3. **Verification Gap**: `xyeena-verify` and `superpowers:verification-before-completion` have same purpose but no coordination. **Risk**: Premature success claims without proper evidence.

4. **Design Audit Multiplication**: 5 design skills (`ui-ux-pro-max`, `impeccable`, `web-design-guidelines`, `design-taste-frontend`, `antislop`) all applicable to UI. **Risk**: User invokes all, creating contradictory recommendations.

5. **Release Pipeline Fragmentation**: `xyeena-release`, `xyeena-handoff`, `superpowers:finishing-a-development-branch` each handle different stage. **Risk**: Release steps skipped or out of order.

---

**No skill files modified during audit.**