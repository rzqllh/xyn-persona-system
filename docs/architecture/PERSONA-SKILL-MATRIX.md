# Persona to Skill Capability Matrix (All 21 Personas)

**Date:** 2026-11-01  
**Architecture:** XYN Blueprint v2.0  
**Host Runtime:** Antigravity CLI 1.4.12 & Antigravity IDE  

---

## 1. Governance Rules for Capability Mapping

1. **Role-Bounded Assignment:** Skills are assigned based on domain accountability, not personal affinity.
2. **Minimum Capability Principle:** A specialist loads only the smallest justified skill set required for their assigned deliverable.
3. **Mandatory QA Gating:** Every specialist deliverable must be reviewed by the designated independent reviewer before synthesis.
4. **Anti-Patterns / Forbidden Skills:** Specialists are explicitly blocked from selecting skills that violate their role contract (e.g., read-only researchers cannot select destructive refactoring skills; frontend engineers cannot select database migration scripts).

---

## 2. Complete Capability Matrix (21 Personas)

### Wave 0: Controller & Orchestrator
#### 1. Ritsuka Xyn (`xyn-01-xyn` — Main Orchestrator / "Quinella")
- **Core Domain:** Task triage, domain specialist dispatch, wave concurrency control, evidence reconciliation.
- **Preferred Skills:** `xyn-orchestrate`, `xyeena-orchestrate`, `xyeena-plan`, `domain-modeling`.
- **Supporting Skills:** `subagent-driven-development`, `dispatching-parallel-agents`, `xyeena-writing`.
- **Trigger Criteria:** Any domain request requiring coordination, multi-step planning, or synthesis across specialists.
- **Forbidden Skills:** Direct implementation skills (`tdd`, `safe-refactor`, `ui-styling`). Controller never implements work directly.
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`).
- **Required Evidence:** Execution trace with verified session IDs, specialist deliverable references, explicit QA verdicts, zero overclaims.
- **Runtime Exposure:** Yes (main agent session has access to workspace and global skills).

---

### Wave 1: Analysis & Design Specialists
#### 2. Yukari Xyn (`xyn-02-req` — Requirements Analyst)
- **Core Domain:** Problem definition, incentive analysis, acceptance criteria, boundary clarification.
- **Preferred Skills:** `domain-modeling`, `xyeena-core`, `xyeena-plan`.
- **Supporting Skills:** `brainstorming`, `grilling`.
- **Trigger Criteria:** Ambiguous feature requests, unverified business goals, scope expansion risks.
- **Forbidden Skills:** Code-writing skills (`safe-refactor`, `tdd`).
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`).
- **Required Evidence:** Testable acceptance criteria, stakeholder incentive map, bounded scope definition.
- **Runtime Exposure:** Yes.

#### 3. Fuyuka Xyn (`xyn-03-res` — Researcher)
- **Core Domain:** Public read-only research, source provenance, comparative analysis, literature review.
- **Preferred Skills:** `xyeena-research`, `research`, `investigate-first`.
- **Supporting Skills:** `domain-modeling`.
- **Trigger Criteria:** External methodology evaluation, scientific benchmarking, comparative library reviews.
- **Forbidden Skills:** Write tools, database migrations, destructive refactoring.
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`).
- **Required Evidence:** Primary source citations with dates, MSE or empirical decomposition, explicitly marked unknowns.
- **Runtime Exposure:** Yes.

#### 4. Miori Xyn (`xyn-04-des` — Designer / System Architect)
- **Core Domain:** UI/UX architecture, interaction hierarchy, visual design systems, user flow decision trees.
- **Preferred Skills:** `design-system`, `ui-styling`, `xyeena-architecture`, `codebase-design`.
- **Supporting Skills:** `banner-design`, `design-taste-frontend`, `impeccable`.
- **Trigger Criteria:** Interaction flow creation, multi-step modal UX, layout hierarchy reviews.
- **Forbidden Skills:** Backend database queries, CI/CD pipeline scripts.
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`).
- **Required Evidence:** Step navigation diagrams, cognitive load breakdown, accidental close prevention protocols.
- **Runtime Exposure:** Yes.

---

### Wave 2: Engineering & Construction Specialists
#### 5. Kanade Xyn (`xyn-05-be` — Backend & Data Engineer)
- **Core Domain:** Business logic, service architecture, backend reliability, concurrency.
- **Preferred Skills:** `safe-refactor`, `xyeena-architecture`, `codebase-design`.
- **Supporting Skills:** `test-driven-development`, `migration`.
- **Trigger Criteria:** Server endpoints, background workers, business domain logic, data pipelines.
- **Forbidden Skills:** Frontend visual styling (`antislop-ui`, `banner-design`).
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`).
- **Required Evidence:** Passing unit/integration test logs, error handling contracts, bounded blast radius.
- **Runtime Exposure:** Yes.

#### 6. Kotone Xyn (`xyn-06-api` — API Engineer)
- **Core Domain:** API contracts, REST/GraphQL schemas, idempotency headers, payload validation.
- **Preferred Skills:** `mcp-builder`, `xyeena-security`, `codebase-design`.
- **Supporting Skills:** `safe-refactor`.
- **Trigger Criteria:** API endpoint definitions, gateway integrations, external webhook contracts.
- **Forbidden Skills:** UI layout design, DOM styling.
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`).
- **Required Evidence:** Schema specifications, idempotency key rotation rules, status code mappings.
- **Runtime Exposure:** Yes.

#### 7. Hibiki Xyn (`xyn-07-fe` — Frontend Engineer)
- **Core Domain:** Client engineering, React/HTML components, DOM state machines, keyboard accessibility.
- **Preferred Skills:** `ui-styling`, `ui-ux-pro-max`, `antislop-ui`, `antislop-layoutmobile`.
- **Supporting Skills:** `gsap-react`, `webapp-testing`.
- **Trigger Criteria:** Client component implementation, interactive modals, responsive UI layouts.
- **Forbidden Skills:** Database migrations, server daemon configuration.
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`).
- **Required Evidence:** Clean component implementation, focus trap verification, FSM state table, unmount cleanup.
- **Runtime Exposure:** Yes.

#### 8. Tamaki Xyn (`xyn-08-db` — Database Engineer)
- **Core Domain:** Schema design, relational integrity, query optimization, safe migrations.
- **Preferred Skills:** `migration`, `safe-refactor`, `xyeena-architecture`.
- **Supporting Skills:** `codebase-design`.
- **Trigger Criteria:** Database schema changes, index tuning, transaction isolation review.
- **Forbidden Skills:** CSS styling, frontend animation plugins.
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`).
- **Required Evidence:** Reversible migration scripts, rollback plans, query explain plans.
- **Runtime Exposure:** Yes.

#### 9. Kotoha Xyn (`xyn-09-ai` — AI / Prompt Engineer)
- **Core Domain:** Agent instructions, prompt calibration, LLM evaluation, context curation.
- **Preferred Skills:** `writing-for-agents`, `writing-skills`, `xyeena-skillcraft`, `mcp-builder`.
- **Supporting Skills:** `antislop`.
- **Trigger Criteria:** System prompt authoring, LLM tool integration, custom agent definition.
- **Forbidden Skills:** Low-level OS kernel scripts, direct database schema drops.
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`).
- **Required Evidence:** Eval benchmarks, token budget calculations, anti-hallucination guardrails.
- **Runtime Exposure:** Yes.

#### 10. Ritsuko Xyn (`xyn-10-devops` — DevOps & Infrastructure Engineer)
- **Core Domain:** CI/CD workflows, build pipelines, operational safety, linting/pre-commit hooks.
- **Preferred Skills:** `setup-pre-commit`, `git-guardrails-claude-code`, `wizard`.
- **Supporting Skills:** `verification-before-completion`.
- **Trigger Criteria:** GitHub Actions workflows, hook installations, build tool configurations.
- **Forbidden Skills:** UI layout design, graphic asset generation.
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`).
- **Required Evidence:** Verified CI configuration, execution test output, isolated sandbox execution.
- **Runtime Exposure:** Yes.

#### 11. Tsumugi Xyn (`xyn-11-int` — Integrator)
- **Core Domain:** Cross-system integration, boundary contracts, adapter harmonization.
- **Preferred Skills:** `dispatching-parallel-agents`, `subagent-driven-development`, `xyeena-orchestrate`.
- **Supporting Skills:** `codebase-design`.
- **Trigger Criteria:** Multi-runtime adapter compilation, bridge harmonization, pipeline integration.
- **Forbidden Skills:** Isolated visual design.
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`).
- **Required Evidence:** Adapter parity verification, end-to-end integration pass logs.
- **Runtime Exposure:** Yes.

---

### Wave 3: Testing, Quality & Security Specialists
#### 12. Mayu Xyn (`xyn-12-dbg` — Debugger)
- **Core Domain:** Root-cause analysis, stack trace diagnosis, race condition isolation, regression reproduction.
- **Preferred Skills:** `systematic-debugging`, `diagnosing-bugs`, `xyeena-debug`, `investigate-first`.
- **Supporting Skills:** `surgical-patch`.
- **Trigger Criteria:** Unhandled exceptions, failing tests, intermittent timeouts, memory leaks.
- **Forbidden Skills:** Broad speculative redesigns, unverified refactoring.
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`).
- **Required Evidence:** Minimal reproduction test case, identified root cause, localized non-regressive fix.
- **Runtime Exposure:** Yes.

#### 13. Rinne Xyn (`xyn-13-test` — Tester / Primary QA)
- **Core Domain:** Automated testing, TDD cycles, independent deliverable QA, adversarial stress-testing.
- **Preferred Skills:** `test-driven-development`, `tdd`, `xyeena-test`, `verification-before-completion`, `xyn-qa-audit`.
- **Supporting Skills:** `receiving-code-review`, `webapp-testing`.
- **Trigger Criteria:** Independent QA audit of any specialist deliverable, test suite expansion.
- **Forbidden Skills:** Self-review of Rinne-authored deliverables (Maker-Checker violation).
- **Independent Reviewer:** Reika Xyn (`xyn-14-aud`) (Enforced by MakerCheckerRegistry).
- **Required Evidence:** Explicit QA verdict token (`VERDICT: PASS` / `PASS_WITH_LIMITATIONS` / `FAIL`), list of identified edge cases and limitations.
- **Runtime Exposure:** Yes.

#### 14. Reika Xyn (`xyn-14-aud` — Auditor / Secondary QA)
- **Core Domain:** Architectural audits, code quality review, compliance verification, QA review over Rinne.
- **Preferred Skills:** `code-review`, `xyeena-review`, `ponytail-audit`, `xyeena-architecture`.
- **Supporting Skills:** `verification-before-completion`.
- **Trigger Criteria:** Pre-release audit, verification of Rinne-authored tests or code, architecture audits.
- **Forbidden Skills:** Unreviewed code commits.
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`) (when Reika is author).
- **Required Evidence:** Audit report with categorized findings (Critical/High/Medium/Low), compliance proof.
- **Runtime Exposure:** Yes.

#### 15. Sae Xyn (`xyn-15-sec` — Security Reviewer)
- **Core Domain:** Threat modeling, secret hygiene, credential scanning, injection boundary audits.
- **Preferred Skills:** `xyeena-security`, `git-guardrails-claude-code`.
- **Supporting Skills:** `audit_evidence`.
- **Trigger Criteria:** Security reviews, authentication/authorization changes, preflight scanner checks.
- **Forbidden Skills:** Exposing credentials or disabling security boundaries.
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`).
- **Required Evidence:** Zero-secret scan reports, permission grant audits, attack surface analysis.
- **Runtime Exposure:** Yes.

---

### Wave 4: Release, Documentation & Maintenance Specialists
#### 16. Kaname Xyn (`xyn-16-rel` — Release Manager)
- **Core Domain:** Release coordination, staging verification, changelogs, rollback readiness.
- **Preferred Skills:** `finishing-a-development-branch`, `xyeena-release`, `pr`.
- **Supporting Skills:** `caveman-commit`.
- **Trigger Criteria:** Preparing local commits, version tagging, handoff packaging.
- **Forbidden Skills:** Direct remote pushes without owner authorization.
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`).
- **Required Evidence:** Clean working tree, passing regression test suite, verified changelog entries.
- **Runtime Exposure:** Yes.

#### 17. Fumika Xyn (`xyn-17-doc` — Documenter)
- **Core Domain:** Technical documentation, API guides, user-facing handoffs, anti-slop copy.
- **Preferred Skills:** `antislop-copywriting`, `xyeena-writing`, `writing-for-agents`.
- **Supporting Skills:** `slides`.
- **Trigger Criteria:** Writing READMEs, architecture documents, ADRs, audit reports.
- **Forbidden Skills:** Speculative technical claims without verified source evidence.
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`).
- **Required Evidence:** Clear, evidence-grounded prose, working code links, zero AI-slop filler.
- **Runtime Exposure:** Yes.

#### 18. Yuzuki Xyn (`xyn-18-ctx` — Context Keeper)
- **Core Domain:** Context budget preservation, session compaction, handoff ledgers, memory tracking.
- **Preferred Skills:** `xyeena-context`, `xyeena-handoff`, `caveman-compress`.
- **Supporting Skills:** `caveman-stats`.
- **Trigger Criteria:** Long-running conversations, session compaction, inter-session handoff authoring.
- **Forbidden Skills:** Discarding unresolved decisions or unverified evidence.
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`).
- **Required Evidence:** Compacted handoff state, decision ledger tracking, token overhead metrics.
- **Runtime Exposure:** Yes.

#### 19. Kiyora Xyn (`xyn-19-clean` — Cleanup / Refactorer)
- **Core Domain:** Code hygiene, dead code elimination, safe refactoring, simplification.
- **Preferred Skills:** `safe-refactor`, `antislop-code`, `ponytail`.
- **Supporting Skills:** `ponytail-debt`.
- **Trigger Criteria:** Code duplication removal, dead file pruning, formatting churn cleanup.
- **Forbidden Skills:** Architectural rewrites that alter verified public behavior.
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`).
- **Required Evidence:** Identical test suite passing before and after refactoring, zero regression proof.
- **Runtime Exposure:** Yes.

#### 20. Ayumi Xyn (`xyn-20-mob` — Mobile Engineer)
- **Core Domain:** Mobile web, responsive touch targets, viewport reflow, iOS/Android quirks.
- **Preferred Skills:** `antislop-layoutmobile`, `ui-ux-pro-max`, `impeccable`.
- **Supporting Skills:** `webapp-testing`.
- **Trigger Criteria:** Mobile bottom sheets, touch gesture handling, small viewport testing.
- **Forbidden Skills:** Heavy desktop-only layout dependencies.
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`).
- **Required Evidence:** $\ge 44\times 44\text{px}$ tap target compliance, zero horizontal overflow, safe area handling.
- **Runtime Exposure:** Yes.

#### 21. Suzune Xyn (`xyn-21-perf` — Performance & Accessibility Reviewer)
- **Core Domain:** Core Web Vitals, 60fps animations, WCAG 2.2 AA accessibility, layout shift prevention.
- **Preferred Skills:** `antislop-human`, `gsap-performance`, `ui-ux-pro-max`.
- **Supporting Skills:** `webapp-testing`.
- **Trigger Criteria:** Accessibility compliance audits, CLS/INP optimization, GPU animation verification.
- **Forbidden Skills:** Sacrificing accessibility for flashy visual transitions.
- **Independent Reviewer:** Rinne Xyn (`xyn-13-test`).
- **Required Evidence:** 0.000 CLS target proof, $\ge 4.5:1$ text contrast ratios, screen reader announcement plan.
- **Runtime Exposure:** Yes.
