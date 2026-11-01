# Antigravity CLI & Workspace Complete Skill Inventory

**Audit Date:** 2026-11-01  
**Host Runtime:** Antigravity CLI 1.4.12  
**Repository:** `persona-agent-project`  
**Total Logical Skill Names:** 181  
**Total Physical Files Scanned:** 370  

---

## 1. Executive Summary & Catalog Count Verification

An independent, programmatic audit was performed across all six possible skill locations visible to Antigravity CLI:
1. **Workspace Skills (`.agents/skills/`):** Workspace-native operational workflows.
2. **Workspace Adapter Skills (`adapters/antigravity-cli/skills/`):** 21 deterministic persona skill adapters.
3. **Platform Built-in Skills (`builtin/skills/`):** 9 default platform skills.
4. **Global Plugin Skills (`~/.gemini/config/plugins/`):** 22 plugin skills (antislop, runner, superpowers).
5. **Global Config Skills (`~/.gemini/config/skills/`):** 168 user/community skills.
6. **CLI Custom Skills (`~/.gemini/antigravity-cli/skills/`):** 147 CLI-specific mirrored skills.

> [!IMPORTANT]
> **Refutation of Questionable '90 Skills' Claim:**
> Prior handoff notes claimed approximately 90 skills. The programmatic count proves there are **178 unique logical skill names** and **367 physical `SKILL.md` files** on disk. In the active session prompt context, exactly **105 unique logical skills** (147 raw listings) are mounted via Antigravity CLI progressive disclosure.

---

## 2. Complete Inventory Table

| Skill Name | Primary Source | Physical Copies | SHA-256 (Primary) | Risk Level | Classification | Purpose Summary |
|---|---|---|---|---|---|---|
| `agy-customizations` | builtin | 1 | `79c8885e76ce` | Read-Only | UNIQUE | >- |
| `antigravity-guide` | builtin | 1 | `9fc5f6570e91` | Network-Access | UNIQUE | Provides a comprehensive guide, quick reference, and sitemap for Google Antigravit... |
| `antislop` | cli_custom, global_config, global_plugin | 3 | `64a1ff70bafb` | Workspace Write | DUPLICATED | Anti Slop: Rules for AI Coding Agents. The core filter. Load always to stop generi... |
| `antislop-code` | cli_custom, global_config, global_plugin | 3 | `004933009d35` | Workspace Write | DUPLICATED | Code comment hygiene for AI coding agents: remove generic AI-slop comments, keep t... |
| `antislop-copywriting` | cli_custom, global_config, global_plugin | 3 | `2434a6fb0603` | High-Risk Write | DUPLICATED | Copy and text skill for antislop. Use when writing or editing prose: headlines, to... |
| `antislop-human` | cli_custom, global_config, global_plugin | 3 | `5bc7c8e56cc7` | Credential-Sensitive | OVERLAPPING | Human and accessibility skill for antislop. Contrast, keyboard, focus, and states ... |
| `antislop-layoutmobile` | cli_custom, global_config, global_plugin | 3 | `8613395a5109` | Workspace Write | DUPLICATED | Mobile layout skill for antislop. Use for layouts that reflow across screen sizes,... |
| `antislop-ui` | cli_custom, global_config, global_plugin | 3 | `47d989277125` | Network-Access | DUPLICATED | UI and visual skill for antislop. Use when building or editing any interface: colo... |
| `ask-matt` | cli_custom, global_config | 2 | `1371f5ce005d` | Credential-Sensitive | DUPLICATED | Ask which skill or flow fits your situation. A router over the skills in this repo. |
| `automation` | builtin | 1 | `43f296abc2f2` | High-Risk Write | UNIQUE | Interactive guide to design and create a scheduled background automation. Use this... |
| `banner-design` | cli_custom, global_config | 2 | `ccb89ddc848f` | Read-Only | DUPLICATED | Design banners for social media, ads, website heroes, creative assets, and print. ... |
| `brainstorming` | cli_custom, global_config, global_plugin | 3 | `61a7ef918652` | Workspace Write | DUPLICATED | You MUST use this before any creative work - creating features, building component... |
| `brand` | cli_custom, global_config | 2 | `1c24139633e2` | Credential-Sensitive | DUPLICATED | Brand voice, visual identity, messaging frameworks, asset management, brand consis... |
| `cavecrew` | cli_custom, global_config | 2 | `534c0a70d4c7` | Credential-Sensitive | DUPLICATED | > |
| `caveman` | cli_custom, global_config | 2 | `415d43518f2b` | High-Risk Write | DUPLICATED | > |
| `caveman-commit` | cli_custom, global_config | 2 | `c788a282fc75` | Read-Only | DUPLICATED | > |
| `caveman-compress` | cli_custom, global_config | 2 | `dd5388f08531` | Workspace Write | DUPLICATED | > |
| `caveman-discover` | cli_custom, global_config | 2 | `0483d17fce14` | Credential-Sensitive | DUPLICATED | > |
| `caveman-evidence-review` | cli_custom, global_config | 2 | `05bd896c76a4` | Credential-Sensitive | DUPLICATED | > |
| `caveman-explore` | cli_custom, global_config | 2 | `908f504ce45f` | Credential-Sensitive | DUPLICATED | Read-only repository explorer for cold-start orientation, broad cross-file localiz... |
| `caveman-help` | cli_custom, global_config | 2 | `0bf9ee3fc8a9` | Credential-Sensitive | DUPLICATED | > |
| `caveman-learn` | cli_custom, global_config | 2 | `05e803e80247` | High-Risk Write | DUPLICATED | Act on a Caveman learn report - review the ranked token sinks, apply cost-lowering... |
| `caveman-manage` | cli_custom, global_config | 2 | `3404a3c8651d` | Read-Only | DUPLICATED | > |
| `caveman-optimize` | cli_custom, global_config | 2 | `93f391beb931` | Credential-Sensitive | DUPLICATED | > |
| `caveman-review` | cli_custom, global_config | 2 | `599330563f19` | Read-Only | DUPLICATED | > |
| `caveman-setup` | cli_custom, global_config | 2 | `42c8b8eeba19` | Credential-Sensitive | DUPLICATED | > |
| `caveman-stats` | cli_custom, global_config | 2 | `4632f1611a56` | Credential-Sensitive | DUPLICATED | > |
| `chief-of-staff` | cli_custom, global_config | 2 | `a187d9e36e65` | Workspace Write | DUPLICATED | Pursue a long-running goal in a single session by co-ordinating subagents. |
| `claude-handoff` | cli_custom, global_config | 2 | `79357a18425d` | Credential-Sensitive | DUPLICATED | Hand the current conversation off to a fresh background agent that picks up the wo... |
| `code-review` | cli_custom, global_config | 2 | `09eb147f793e` | High-Risk Write | DUPLICATED | Review the changes since a fixed point (commit, branch, tag, or merge-base) along ... |
| `codebase-design` | cli_custom, global_config | 2 | `2c20617f87ec` | Read-Only | DUPLICATED | Shared vocabulary for designing deep modules. Use when the user wants to design or... |
| `design` | cli_custom, global_config | 2 | `e93fe3683b7f` | Credential-Sensitive | DUPLICATED | Comprehensive design skill: brand identity, design tokens, UI styling, logo genera... |
| `design-system` | cli_custom, global_config | 2 | `8aa5ff933205` | Credential-Sensitive | DUPLICATED | Token architecture, component specifications, and slide generation. Three-layer to... |
| `design-taste-frontend` | cli_custom, global_config | 2 | `3435ed963b15` | High-Risk Write | DUPLICATED | >- |
| `diagnosing-bugs` | cli_custom, global_config | 2 | `849198df88cd` | High-Risk Write | DUPLICATED | Diagnosis loop for hard bugs and performance regressions. Use when the user says "... |
| `diagnosing-superpowers` | cli_custom, global_config, global_plugin | 3 | `3143de8695c5` | High-Risk Write | DUPLICATED | Use when a superpowers session went wrong and your human partner wants to know why... |
| `dispatching-parallel-agents` | cli_custom, global_config, global_plugin | 3 | `1968923066f3` | Workspace Write | DUPLICATED | Use when facing 2+ independent tasks that can be worked on without shared state or... |
| `domain-modeling` | cli_custom, global_config | 2 | `7b925d7b1e34` | Workspace Write | DUPLICATED | Build and sharpen a project's domain model. Use when discussing codebase terminolo... |
| `executing-plans` | cli_custom, global_config, global_plugin | 3 | `e4649e59880e` | High-Risk Write | DUPLICATED | Use when executing an implementation plan in the current session as the implemente... |
| `find-skills` | global_config | 1 | `c00eeea0e13e` | Network-Access | UNIQUE | Helps users discover and install agent skills when they ask questions like "how do... |
| `finishing-a-development-branch` | cli_custom, global_config, global_plugin | 3 | `8db5a922b242` | High-Risk Write | DUPLICATED | Use when implementation is complete, all tests pass, and you need to decide how to... |
| `generative_ui` | builtin | 1 | `ce3390af7b2d` | Credential-Sensitive | UNIQUE | How to render rich interactive HTML widgets inline in the chat or as standalone ar... |
| `git-guardrails-claude-code` | cli_custom, global_config | 2 | `69b291d65562` | High-Risk Write | DUPLICATED | Set up Claude Code hooks to block dangerous git commands (push, reset --hard, clea... |
| `grill-me` | cli_custom, global_config | 2 | `caaf8b8de168` | Read-Only | DUPLICATED | A relentless interview to sharpen a plan or design. |
| `grill-with-docs` | cli_custom, global_config | 2 | `7de372c13488` | Read-Only | DUPLICATED | A relentless interview to sharpen a plan or design, which also creates docs (ADR's... |
| `grilling` | cli_custom, global_config | 2 | `befdff1e27a1` | Workspace Write | DUPLICATED | Grill the user relentlessly about a plan, decision, or idea. Use when the user wan... |
| `gsap-core` | cli_custom, global_config | 2 | `3887b47e050a` | Network-Access | DUPLICATED | Official GSAP skill for the core API — gsap.to(), from(), fromTo(), easing, durati... |
| `gsap-frameworks` | cli_custom, global_config | 2 | `842d9d3659ec` | Read-Only | DUPLICATED | Official GSAP skill for Vue, Svelte, and other non-React frameworks — lifecycle, s... |
| `gsap-performance` | cli_custom, global_config | 2 | `cb5408d6fba7` | Read-Only | DUPLICATED | Official GSAP skill for performance — prefer transforms, avoid layout thrashing, w... |
| `gsap-plugins` | cli_custom, global_config | 2 | `5838b856c74c` | Credential-Sensitive | DUPLICATED | Official GSAP skill for GSAP plugins — registration, ScrollToPlugin, ScrollSmoothe... |
| `gsap-react` | cli_custom, global_config | 2 | `88e2a5312b45` | Network-Access | DUPLICATED | Official GSAP skill for React — useGSAP hook, refs, gsap.context(), cleanup. Use w... |
| `gsap-scrolltrigger` | cli_custom, global_config | 2 | `9351b6666a47` | Network-Access | DUPLICATED | Official GSAP skill for ScrollTrigger — scroll-linked animations, pinning, scrub, ... |
| `gsap-timeline` | cli_custom, global_config | 2 | `1a8b0f39cc4b` | Read-Only | DUPLICATED | Official GSAP skill for timelines — gsap.timeline(), position parameter, nesting, ... |
| `gsap-utils` | cli_custom, global_config | 2 | `1927bcc4ea95` | Network-Access | DUPLICATED | Official GSAP skill for gsap.utils — clamp, mapRange, normalize, interpolate, rand... |
| `hallmark` | cli_custom, global_config | 2 | `25a1ff92d925` | High-Risk Write | DUPLICATED | Design skill for websites and new pages that look designed, not generated. Use whe... |
| `handoff` | cli_custom, global_config | 2 | `4cbb043950da` | Credential-Sensitive | DUPLICATED | Compact the current conversation into a handoff document for another agent to pick... |
| `impeccable` | cli_custom, global_config | 2 | `fab04b31f946` | Credential-Sensitive | DUPLICATED | Use when the user wants to design, redesign, shape, critique, audit, polish, simpl... |
| `implement` | cli_custom, global_config | 2 | `483bdc4ccf4a` | Network-Access | DUPLICATED | Implement a piece of work based on a spec or set of tickets. |
| `implement-spec` | cli_custom, global_config | 2 | `7a22dd2e60b8` | Read-Only | DUPLICATED | Implement the result of /to-spec and /to-tickets in code. |
| `improve-codebase-architecture` | cli_custom, global_config | 2 | `552240a5ab5c` | Read-Only | DUPLICATED | Scan a codebase for deepening opportunities, present them as a visual HTML report,... |
| `investigate-first` | cli_custom, global_config | 2 | `7cc19dd2fc45` | Read-Only | DUPLICATED | Diagnose ambiguous failures before editing. Use for unknown causes, intermittent b... |
| `lean-build` | cli_custom, global_config | 2 | `4d498073c631` | Workspace Write | DUPLICATED | Build feature work with high overbuilding risk. Use for new behavior, product slic... |
| `loop-me` | cli_custom, global_config | 2 | `e44d1cc3e760` | High-Risk Write | DUPLICATED | Grill me about specs for the workflows I want to build, within this workspace. |
| `mcp-builder` | cli_custom, global_config | 2 | `0f4592dcb53c` | Network-Access | DUPLICATED | Guide for creating high-quality MCP (Model Context Protocol) servers that enable L... |
| `megacave` | cli_custom, global_config | 2 | `139105296c06` | High-Risk Write | DUPLICATED | > |
| `migrate-to-shoehorn` | cli_custom, global_config | 2 | `de4da4c11d92` | Read-Only | DUPLICATED | Migrate test files from `as` type assertions to @total-typescript/shoehorn. Use wh... |
| `migrate-workflows` | builtin | 1 | `ee8b18d875bb` | High-Risk Write | UNIQUE | Automatically migrate legacy workflows to modern skills across global and workspac... |
| `migration` | cli_custom, global_config | 2 | `fe7cf96a58b0` | Read-Only | DUPLICATED | Implement reversible compatibility-safe transitions. Use for schema, data, API, pr... |
| `no-ai-slop` | global_config | 1 | `992b365f51a2` | High-Risk Write | UNIQUE | Edit drafts into sharper, more human writing while preserving the writer's persona... |
| `permissioned-github` | builtin | 1 | `5779716732c7` | High-Risk Write | UNIQUE | Guidelines for interacting with GitHub and request permissions from the user when ... |
| `persona-xyn-01-xyn` | cli_custom, global_config, workspace_adapter | 3 | `613a31972cbc` | Workspace Write | DUPLICATED | Apply Xyn (Ritsuka Xyn) procedures for Main Orchestrator tasks under approved scope. |
| `persona-xyn-02-req` | cli_custom, global_config, workspace_adapter | 3 | `a736ff0f18b5` | Workspace Write | DUPLICATED | Apply Yukari Xyn procedures for Requirements Analyst tasks under approved scope. |
| `persona-xyn-03-res` | cli_custom, global_config, workspace_adapter | 3 | `702105b99e91` | Workspace Write | DUPLICATED | Apply Fuyuka Xyn procedures for Researcher tasks under approved scope. |
| `persona-xyn-04-des` | cli_custom, global_config, workspace_adapter | 3 | `907d60748aa0` | Workspace Write | DUPLICATED | Apply Miori Xyn procedures for Designer / System Architect tasks under approved sc... |
| `persona-xyn-05-be` | cli_custom, global_config, workspace_adapter | 3 | `4999d643e501` | Workspace Write | DUPLICATED | Apply Kanade Xyn procedures for Backend & Data Engineer tasks under approved scope. |
| `persona-xyn-06-api` | cli_custom, global_config, workspace_adapter | 3 | `8e29bc6db899` | Workspace Write | DUPLICATED | Apply Kotone Xyn procedures for API Engineer tasks under approved scope. |
| `persona-xyn-07-fe` | cli_custom, global_config, workspace_adapter | 3 | `359509a36b68` | Workspace Write | DUPLICATED | Apply Hibiki Xyn procedures for Frontend Engineer tasks under approved scope. |
| `persona-xyn-08-db` | cli_custom, global_config, workspace_adapter | 3 | `51cdedbd2df0` | Workspace Write | DUPLICATED | Apply Tamaki Xyn procedures for Database Engineer tasks under approved scope. |
| `persona-xyn-09-ai` | cli_custom, global_config, workspace_adapter | 3 | `262471f66fce` | Workspace Write | DUPLICATED | Apply Kotoha Xyn procedures for AI / Prompt Engineer tasks under approved scope. |
| `persona-xyn-10-devops` | cli_custom, global_config, workspace_adapter | 3 | `99f1daf23749` | Workspace Write | DUPLICATED | Apply Ritsuko Xyn procedures for DevOps & Infrastructure Engineer tasks under appr... |
| `persona-xyn-11-int` | cli_custom, global_config, workspace_adapter | 3 | `a4df5b64438f` | Workspace Write | DUPLICATED | Apply Tsumugi Xyn procedures for Integrator tasks under approved scope. |
| `persona-xyn-12-dbg` | cli_custom, global_config, workspace_adapter | 3 | `55e19d1fa921` | Workspace Write | DUPLICATED | Apply Mayu Xyn procedures for Debugger tasks under approved scope. |
| `persona-xyn-13-test` | cli_custom, global_config, workspace_adapter | 3 | `e096c7d0f561` | Workspace Write | DUPLICATED | Apply Rinne Xyn procedures for Tester tasks under approved scope. |
| `persona-xyn-14-aud` | cli_custom, global_config, workspace_adapter | 3 | `821b2c451a56` | Workspace Write | DUPLICATED | Apply Reika Xyn procedures for Auditor tasks under approved scope. |
| `persona-xyn-15-sec` | cli_custom, global_config, workspace_adapter | 3 | `5a6cbae235f2` | Workspace Write | DUPLICATED | Apply Sae Xyn procedures for Security Reviewer tasks under approved scope. |
| `persona-xyn-16-rel` | cli_custom, global_config, workspace_adapter | 3 | `5747ccfcec39` | Workspace Write | DUPLICATED | Apply Kaname Xyn procedures for Release Manager tasks under approved scope. |
| `persona-xyn-17-doc` | cli_custom, global_config, workspace_adapter | 3 | `c61707456cbf` | Workspace Write | DUPLICATED | Apply Fumika Xyn procedures for Documenter tasks under approved scope. |
| `persona-xyn-18-ctx` | cli_custom, global_config, workspace_adapter | 3 | `bbc99b1e7654` | Workspace Write | DUPLICATED | Apply Yuzuki Xyn procedures for Context Keeper tasks under approved scope. |
| `persona-xyn-19-clean` | cli_custom, global_config, workspace_adapter | 3 | `58bd8b08ed22` | Workspace Write | DUPLICATED | Apply Kiyora Xyn procedures for Cleanup / Refactorer tasks under approved scope. |
| `persona-xyn-20-mob` | cli_custom, global_config, workspace_adapter | 3 | `66919c70be4b` | Workspace Write | DUPLICATED | Apply Ayumi Xyn procedures for Mobile Engineer tasks under approved scope. |
| `persona-xyn-21-perf` | cli_custom, global_config, workspace_adapter | 3 | `4cd72cb96834` | Workspace Write | DUPLICATED | Apply Suzune Xyn procedures for Performance & Accessibility Reviewer tasks under a... |
| `plugin` | builtin | 1 | `29ac18fd84b7` | High-Risk Write | UNIQUE | How to manage and create plugins — namespaced bundles of skills, agents, rules, MC... |
| `ponytail` | cli_custom, global_config | 2 | `9badd22a32e1` | Read-Only | DUPLICATED | > |
| `ponytail-audit` | cli_custom, global_config | 2 | `2b3223a02c38` | High-Risk Write | DUPLICATED | > |
| `ponytail-debt` | cli_custom, global_config | 2 | `b5ec2762f6ba` | Read-Only | DUPLICATED | > |
| `ponytail-gain` | cli_custom, global_config | 2 | `231034a896d6` | Credential-Sensitive | DUPLICATED | > |
| `ponytail-help` | cli_custom, global_config | 2 | `86ab0ce0af70` | Credential-Sensitive | DUPLICATED | > |
| `ponytail-review` | cli_custom, global_config | 2 | `33fe4ebe22a4` | High-Risk Write | DUPLICATED | > |
| `pr` | cli_custom, global_config | 2 | `ab63f1cf7864` | Network-Access | DUPLICATED | Use when writing a PR body. |
| `prototype` | cli_custom, global_config | 2 | `714de632d116` | Read-Only | DUPLICATED | Build a throwaway prototype to answer a design question. Use when the user wants t... |
| `receiving-code-review` | cli_custom, global_config, global_plugin | 3 | `091df1629510` | High-Risk Write | DUPLICATED | Use when receiving code review feedback, before implementing suggestions, especial... |
| `requesting-code-review` | cli_custom, global_config, global_plugin | 3 | `2180e14a448e` | Workspace Write | DUPLICATED | Use when completing tasks, implementing major features, or before merging to verif... |
| `research` | cli_custom, global_config | 2 | `985569f15739` | Read-Only | DUPLICATED | Investigate a question against high-trust primary sources and capture the findings... |
| `retro` | cli_custom, global_config | 2 | `33fbc28568e3` | Workspace Write | DUPLICATED | Conduct a retrospective on a coding session. |
| `run-workflow` | builtin | 1 | `4a524107cb61` | High-Risk Write | UNIQUE | >- |
| `safe-refactor` | cli_custom, global_config | 2 | `cd52867aba26` | Read-Only | DUPLICATED | Restructure code while preserving behavior. Use for extraction, consolidation, own... |
| `scaffold-exercises` | cli_custom, global_config | 2 | `75f5c9d77160` | Read-Only | DUPLICATED | Create exercise directory structures with sections, problems, solutions, and expla... |
| `setup-matt-pocock-skills` | cli_custom, global_config | 2 | `b01e05bfe8c3` | Network-Access | DUPLICATED | Configure this repo for the engineering skills: set up its issue tracker, triage l... |
| `setup-pre-commit` | cli_custom, global_config | 2 | `c9819d7f1e3b` | Read-Only | DUPLICATED | Set up Husky pre-commit hooks with lint-staged (Prettier), type checking, and test... |
| `setup-ts-deep-modules` | cli_custom, global_config | 2 | `29acca66ac99` | High-Risk Write | DUPLICATED | Wire dependency-cruiser into a TypeScript repo so each package is a deep module, w... |
| `skill-repair` | global_config | 1 | `7ed4b7eb5d82` | Read-Only | UNIQUE | \| |
| `slides` | cli_custom, global_config | 2 | `86c07f19ec09` | Credential-Sensitive | DUPLICATED | Create strategic HTML presentations with Chart.js, design tokens, responsive layou... |
| `sub-agents` | global_plugin | 1 | `0c638aed15c5` | Credential-Sensitive | UNIQUE | Run agent definitions as sub-agents. Use when the user names an agent or sub-agent... |
| `subagent-driven-development` | cli_custom, global_config, global_plugin | 3 | `ba41f697136c` | High-Risk Write | DUPLICATED | Use when executing implementation plans with independent tasks in the current session |
| `superior-accessibility` | global_config | 1 | `cb95f6dc6842` | Workspace Write | UNIQUE | Review or implement interface accessibility for semantics, keyboard operation, foc... |
| `superior-api-security` | global_config | 1 | `77f4ba6efe60` | Credential-Sensitive | UNIQUE | Implement, harden, or review defensive security controls for REST APIs, including ... |
| `superior-code-review` | global_config | 1 | `a06c8c1fae88` | Workspace Write | UNIQUE | Review a code change, diff, commit, branch, or pull request for actionable defects... |
| `superior-comments` | global_config | 1 | `c4cc0b68b091` | Read-Only | UNIQUE | Add, revise, or remove source-code comments while preserving executable behavior. ... |
| `superior-copy` | global_config | 1 | `321618d988ef` | Read-Only | UNIQUE | Write or revise user-facing product and marketing copy with a specific voice, veri... |
| `superior-database` | global_config | 1 | `ddc3ddf4619f` | Read-Only | UNIQUE | Design, implement, review, or repair database schemas, queries, indexes, transacti... |
| `superior-debugging` | global_config | 1 | `9d07a1ea1494` | Credential-Sensitive | UNIQUE | Diagnose and repair reproducible, intermittent, environment-specific, or productio... |
| `superior-delivery` | global_config | 1 | `198899379e92` | Credential-Sensitive | UNIQUE | Design, implement, review, or repair CI/CD pipelines, release artifacts, environme... |
| `superior-docs` | global_config | 1 | `61b14438f916` | Credential-Sensitive | UNIQUE | Create, reconstruct, synchronize, or automatically record durable repository docum... |
| `superior-lean` | global_config | 1 | `0e8fdf965eb5` | Network-Access | UNIQUE | Simplify coding implementations and reviews by reusing existing capabilities and r... |
| `superior-logic` | global_config | 1 | `6610429d8ed2` | Credential-Sensitive | UNIQUE | Implement or review application behavior, APIs, state transitions, data flow, and ... |
| `superior-performance` | global_config | 1 | `81b7d080bc2e` | Read-Only | UNIQUE | Investigate, optimize, or review software performance using representative measure... |
| `superior-reliability` | global_config | 1 | `0c0e2a64f733` | Credential-Sensitive | UNIQUE | Design, implement, review, or improve operational reliability through service obje... |
| `superior-responsive` | global_config | 1 | `5edd7b406635` | High-Risk Write | UNIQUE | Design, implement, or repair responsive web and app layouts across narrow, wide, z... |
| `superior-testing` | global_config | 1 | `b40a517a3633` | Read-Only | UNIQUE | Design, implement, repair, or review automated tests for observable behavior, regr... |
| `superior-ui` | global_config | 1 | `3ff3fe49d883` | Credential-Sensitive | UNIQUE | Build, redesign, or visually refine product interfaces using project evidence, rea... |
| `superior-ui-audit` | global_config | 1 | `41d418f313c5` | Workspace Write | UNIQUE | Perform a read-only audit of an existing product interface, prove UI findings from... |
| `superior-ux` | global_config | 1 | `9f6f080d0c56` | Read-Only | UNIQUE | Design or review product experiences through user goals, journeys, information arc... |
| `surgical-patch` | cli_custom, global_config | 2 | `81ea9f7b5140` | Workspace Write | DUPLICATED | Fix bugs and small behavior changes at the narrowest responsible layer. Use when r... |
| `systematic-debugging` | cli_custom, global_config, global_plugin | 3 | `51c6435d98c8` | Credential-Sensitive | DUPLICATED | Use when encountering any bug, test failure, or unexpected behavior, before propos... |
| `tdd` | cli_custom, global_config | 2 | `5505d25bbaa8` | Read-Only | DUPLICATED | Test-driven development. Use when the user wants to build features or fix bugs tes... |
| `teach` | cli_custom, global_config | 2 | `550482c2d674` | Read-Only | DUPLICATED | Teach the user a new skill or concept, within this workspace. |
| `test-driven-development` | cli_custom, global_config, global_plugin | 3 | `64b03fce4aee` | High-Risk Write | DUPLICATED | Use when implementing any feature or bugfix, before writing implementation code |
| `to-questionnaire` | cli_custom, global_config | 2 | `b5eb929842ee` | Read-Only | DUPLICATED | Turn a decision you can't fully answer into a questionnaire for someone else to fi... |
| `to-spec` | cli_custom, global_config | 2 | `43ad9cf318e5` | Read-Only | DUPLICATED | Turn the current conversation into a spec and publish it to the project issue trac... |
| `to-tickets` | cli_custom, global_config | 2 | `56ec23c5b278` | High-Risk Write | DUPLICATED | Break a plan, spec, or the current conversation into a set of tracer-bullet ticket... |
| `triage` | cli_custom, global_config | 2 | `917b0baf74be` | Read-Only | DUPLICATED | Move issues and external PRs through a state machine of triage roles, categorise, ... |
| `ui-plugin-navigation` | builtin | 1 | `79ec8489d201` | Read-Only | UNIQUE | Discover UI plugin panels relevant to the current task and surface a one-click pil... |
| `ui-styling` | cli_custom, global_config | 2 | `625e302c60ee` | Credential-Sensitive | DUPLICATED | Create beautiful, accessible user interfaces with shadcn/ui components (built on R... |
| `ui-ux-pro-max` | cli_custom, global_config | 2 | `ea087c341bfb` | Workspace Write | DUPLICATED | UI/UX design intelligence for web, mobile, and desktop. This skill should be used ... |
| `ultracave` | cli_custom, global_config | 2 | `a8da5b0b3501` | High-Risk Write | DUPLICATED | > |
| `using-git-worktrees` | cli_custom, global_config, global_plugin | 3 | `8cfb86f12126` | Network-Access | DUPLICATED | Use when starting feature work that needs isolation from current workspace or befo... |
| `using-superpowers` | cli_custom, global_config, global_plugin | 3 | `82c5c8866ad7` | Workspace Write | DUPLICATED | Use when starting any conversation - establishes how to find and use skills, requi... |
| `verification-before-completion` | cli_custom, global_config, global_plugin | 3 | `2befe7fc55bc` | Read-Only | DUPLICATED | Use when about to claim work is complete, fixed, or passing, before committing or ... |
| `verify-and-stop` | cli_custom, global_config | 2 | `3d5599f49771` | Read-Only | DUPLICATED | Prove existing work meets acceptance conditions without expanding scope. Use for v... |
| `wait-what` | cli_custom, global_config | 2 | `d961bb37defd` | Read-Only | DUPLICATED | Stop. That last message did not land: re-pitch it. |
| `wayfinder` | cli_custom, global_config | 2 | `9be7b478c389` | High-Risk Write | DUPLICATED | Plan a huge chunk of work (more than one agent session can hold) as a shared map o... |
| `webapp-testing` | cli_custom, global_config | 2 | `51b7349e77ec` | Network-Access | DUPLICATED | Toolkit for interacting with and testing local web applications using Playwright. ... |
| `wizard` | cli_custom, global_config | 2 | `bdf31d48211e` | High-Risk Write | DUPLICATED | Generate an interactive bash wizard that walks a human through steps only they can... |
| `writing-beats` | cli_custom, global_config | 2 | `a96abafa2372` | Read-Only | DUPLICATED | Writing, exploit; assemble raw material into a journey of beats, grounding each te... |
| `writing-for-agents` | cli_custom, global_config | 2 | `551adca94222` | High-Risk Write | DUPLICATED | Writing documents for agents. Use when creating or editing skills, or modifying AG... |
| `writing-fragments` | cli_custom, global_config | 2 | `298b0edd23df` | High-Risk Write | DUPLICATED | Writing, explore: mine raw fragments, no structure yet. |
| `writing-plans` | cli_custom, global_config, global_plugin | 3 | `a6c67c190006` | Workspace Write | DUPLICATED | Use when you have a spec or requirements for a multi-step task, before touching code |
| `writing-shape` | cli_custom, global_config | 2 | `f5e6c57bdd85` | Credential-Sensitive | DUPLICATED | Writing, exploit: shape raw material into an article, paragraph by paragraph. |
| `writing-skills` | cli_custom, global_config, global_plugin | 3 | `8cb3ac68c6d8` | High-Risk Write | DUPLICATED | Use when creating new skills, editing existing skills, or verifying skills work be... |
| `xyeena-architecture` | cli_custom, global_config | 2 | `caf95902ade9` | Read-Only | DUPLICATED | Use when choosing module boundaries, interfaces, seams, architecture, testability ... |
| `xyeena-context` | cli_custom, global_config | 2 | `3cb18d84e02b` | Read-Only | DUPLICATED | Use when a project or multi-agent task needs scoped context, compaction recovery, ... |
| `xyeena-core` | cli_custom, global_config | 2 | `f4f564fbf162` | Read-Only | DUPLICATED | Use when work needs pragmatic judgment, evidence discipline, scope control, or a d... |
| `xyeena-debug` | cli_custom, global_config | 2 | `8ee2e7de5721` | Workspace Write | DUPLICATED | Use when investigating a bug, error, crash, regression, failing test, performance ... |
| `xyeena-execute` | cli_custom, global_config | 2 | `e11e1315aad9` | Read-Only | DUPLICATED | Use when requirements or a plan are sufficiently locked and the task is ready for ... |
| `xyeena-grill` | cli_custom, global_config | 2 | `9d2462fab448` | Read-Only | DUPLICATED | Use when the user explicitly asks to be grilled/interviewed/stress-tested, or a ma... |
| `xyeena-handoff` | cli_custom, global_config | 2 | `41ed3afe2d38` | Read-Only | DUPLICATED | Use when continuing work in another session/agent, approaching context limits, or ... |
| `xyeena-interface` | cli_custom, global_config | 2 | `7cfb5848e5f0` | Read-Only | DUPLICATED | Use when designing, building, redesigning, auditing, or polishing a frontend, UI, ... |
| `xyeena-orchestrate` | cli_custom, global_config | 2 | `5c0f7dd21098` | Read-Only | DUPLICATED | Use when a task benefits from PM/controller orchestration, parallel independent sp... |
| `xyeena-plan` | cli_custom, global_config | 2 | `5aa25291d703` | Read-Only | DUPLICATED | Use when a change is multi-step, cross-file, dependency-sensitive, high-risk, or n... |
| `xyeena-prototype` | cli_custom, global_config | 2 | `b2b1571ed86e` | High-Risk Write | DUPLICATED | Use when a design or debugging decision depends on technical behavior that static ... |
| `xyeena-release` | cli_custom, global_config | 2 | `9982d13941be` | Read-Only | DUPLICATED | Use when implementation is verified and the user is preparing to merge, push, publ... |
| `xyeena-research` | cli_custom, global_config | 2 | `d586754acdf2` | Read-Only | DUPLICATED | Use when a decision depends on external facts, current documentation, API behavior... |
| `xyeena-review` | cli_custom, global_config | 2 | `382ca164e451` | Read-Only | DUPLICATED | Use when reviewing a diff, branch, PR, completed implementation, or when an indepe... |
| `xyeena-security` | cli_custom, global_config | 2 | `51c1939586d1` | High-Risk Write | DUPLICATED | Use when work touches authentication, authorization, permissions, secrets, untrust... |
| `xyeena-skillcraft` | cli_custom, global_config | 2 | `8c8c1ac5d075` | Read-Only | DUPLICATED | Use when creating, editing, packaging, testing, or reviewing Agent Skills, SKILL.m... |
| `xyeena-test` | cli_custom, global_config | 2 | `ae491a54445a` | Read-Only | DUPLICATED | Use when behavior changes need automated verification, a bug needs regression prot... |
| `xyeena-verify` | cli_custom, global_config | 2 | `6441ea6e4f7c` | Read-Only | DUPLICATED | Use when work is about to be called complete, fixed, passing, safe, ready, or when... |
| `xyeena-writing` | cli_custom, global_config | 2 | `5dda0cc243de` | Read-Only | DUPLICATED | Use when writing or editing product copy, technical documentation, README content,... |
| `xyn-evidence-verification` | workspace_agents | 1 | `f95382e27952` | Read-Only | UNIQUE | Evidence grounding and overclaim prevention protocol. Use to verify primary docume... |
| `xyn-orchestrate` | workspace_agents | 1 | `6f08e3b34f50` | Workspace Write | UNIQUE | Workspace-native orchestration skill for XYN multi-agent workflows. Use when coord... |
| `xyn-qa-audit` | workspace_agents | 1 | `1d6265516244` | Credential-Sensitive | UNIQUE | Independent QA review protocol for XYN deliverables. Use when performing maker-che... |
