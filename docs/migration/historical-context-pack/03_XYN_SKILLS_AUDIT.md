# XYN Skills Reference & Conflict Audit

**Checked:** 2026-10-30, public GitHub repository landing pages/selected SKILL.md docs.  
**What happened:** public documentation reviewed only; no third-party skills installed into the ChatGPT hosted harness or owner's Windows system, no scripts executed, no hooks activated. The available ChatGPT installed skill catalog did not list these requested third-party repos. This is not a complete line-by-line security audit of upstream code or installation lifecycle.

## Phase 1 — Design references

| Repo | Specific value | Overlap / activation caveat |
|---|---|---|
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Critique, polish, audit, accessibility/performance diagnostics and design refinement; strongest for existing UIs. | Competes for design-direction/anti-slop review with Hallmark/Taste/Anti-slop. Some CLI setup writes context files. |
| [Nutlope/hallmark](https://github.com/Nutlope/hallmark) | Opinionated original visual direction, theme/material system, browser checks and hard quality floor; explicit redesign/audit modes. | Its auto theme choices can conflict with established DESIGN.md/brand or explicit reference. `redesign` is a write, `audit` is read-only. Optional installs may add browser tooling/hooks. |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | Design intelligence and system recommendations across multiple coding-agent hosts. | Large opinionated design guidance can conflict with art direction selected by Hallmark or Taste. Different CLI per host, so don't assume same `npx skills` install behavior. |
| [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) | Art direction, reference images and real browser screenshots. | Alternative visual ideation process to Hallmark; scripts require Node 22+ and a browser. Do not run several art-direction generators on one task by default. |
| [miqdadbadjuber/anti-slop](https://github.com/miqdadbadjuber/anti-slop) | Filter generic AI UI/text/code, no prescribed palette. | Source says `DESIGN.md` is required for a properly directed UI ship; should be an independent finishing filter, not conflicting art director. |
| [greensock/gsap-skills](https://github.com/greensock/gsap-skills) | Official GSAP best practices, timelines and scroll animation. | **Conditional**: only when GSAP is selected/authorized, not a mandate to add GSAP to project dependencies. Existing Motion/Framer or no-animation choices prevail. |
| [google-labs-code/design.md](https://github.com/google-labs-code/design.md) | `DESIGN.md` visual identity format. | **Reference clone only**, not a skill install. Project design is source of truth after owner review. |
| [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md) | Collection of design-system examples. | **Reference clone only**. Do not copy other brand identities verbatim or override project design. |

### Recommended guarded invocation sequence (proposal only)

1. Understand user requirements and existing `DESIGN.md`/product constraints (Yukari/Miori, scope read-only unless approved).
2. Select **one primary** visual-direction approach if creating a new direction: Hallmark **or** Taste **or** project-specified system. UI/UX Pro Max may provide bounded domain reference but not compete as second art director.
3. Use **Impeccable** for targeted critique/audit of an existing page or at controlled finishing stage; avoid rewriting a user-approved visual direction automatically.
4. Use **Anti-slop** as an optional final audit filter, tied to actual `DESIGN.md`; prioritize objective contrast, keyboard navigation, reduced motion, focus, responsive behavior.
5. Use **GSAP skill** only for a task implementing GSAP where user-approved dependency permits.
6. Report contradictory design rules before simultaneous activation of overlapping design skills. The owner explicitly asked to **install all Phase 1 skills but not activate all of them simultaneously without approval**; installation on the owner's machine has not happened in this session.

**Potential conflicts:** Hallmark chooses theme vs preapproved design tokens; Taste art direction vs Hallmark direction; multiple anti-slop filters imposing different aesthetic prohibitions; GSAP vs installed `motion`; programmatic setup writing files when owner requested audit-only. Technical accessibility/security constraints and owner-approved design system supersede stylistic preferences.

## Phase 2 — Engineering and productivity

| Repo | Intended subset | Governance issue |
|---|---|---|
| [obra/superpowers](https://github.com/obra/superpowers) | Existing install: skip duplicate; otherwise reference for planning, TDD and reviews. | **Workflow governor** — conflicts with Xyeena Rig orchestration and potentially Ritsuka task ownership. Never run two competing governors. |
| [mattpocock/skills](https://github.com/mattpocock/skills) | `/grill-me` for undecided decisions, `/handoff` for compact continuity, and engineering skills only when needed. | `/grill-me` must not reopen already approved Q1–Q20. `/handoff` instructions require redaction and referencing existing sources, not manufacturing a second authority. |
| [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | `ponytail`, `ponytail-help` per owner instructions; YAGNI / lean implementation. | Can undercut completeness of evidence/reporting if applied indiscriminately; use for code simplification, not stripping mandatory QA or role content. Repository provides other commands too; owner has selected only these two. |
| [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) | **Skill only** via `npx skills add JuliusBrussee/caveman`. | **DO NOT** use repo `install.sh` / `install.ps1` / proxy install, because hooks/statusline/MCP proxy can change host behavior. Overcompression conflicts with natural persona differentiation, full names and QA evidence. |
| [anthropics/skills](https://github.com/anthropics/skills) | **Only** `webapp-testing` and `mcp-builder`. | `webapp-testing` supports Playwright checks of web apps; `mcp-builder` supports MCP tool design. Neither authorizes installing an MCP server in a host. |

**Method fallback:** owner's stated installer fallback is `npx skills add <owner>/<repo>` when a README is unclear; still inspect files, scope and target agent before executing. `npx` executes third-party software and is **not** just reading instructions. The owner has not granted deployment to the local Windows computer in this turn.

## Phase 3 — User repositories: explicit approval gate

1. [Xyeena Rig](https://github.com/rzqllh/xyeena): owner pins wizard `npx --yes xyeena-agent@0.4.1 setup`; README states main source contains changes **not yet published as 0.4.1**. Source describes 19 skills and optional harness. No installation or workflow governor activation without approval. For future read-only review, inspect changelog and compare actual `0.4.1` package to current main; don't assume parity.
2. [Simpul / SubagentBridge](https://github.com/rzqllh/SubagentBridge): owner pins **v1.1.3**, despite current README advertising **v1.1.4**. v1.1.3 release notes explicitly say OS worker isolation (E18) and independently authenticated human approvals are **BLOCKED**. Never claim E18, 9Router, or live supervisor readiness. Clone/checkout/venv/install/tests only after approval; adding `mcp_config.example.json` into a host alters the security trust boundary and needs a **separate explicit approval**. Worker same-OS-identity access is not a sandbox.
3. [Superior Skills candidate](https://github.com/kodekateam/superior-skills): repository currently exists, but this does **not** resolve whether it is exactly the Superior Skills named by Xyeena README. Owner confirmation required before installing. Extra role-specific skills/design rules can compete with Xyeena and Phase 1; don't enable a second governor.

## Phase 4 — Support packages: ask before changing `frontend/`

- UI: `npx shadcn@latest init`, `npm i motion lucide-react`.
- Tests and accessibility: `npm i -D @playwright/test @axe-core/playwright`.
- Security scanners (only after explicit permission): `gitleaks`, `semgrep`, `osv-scanner`.
- Missing tool/test or blocked access → `INCOMPLETE`/`NOT_TESTED`; **not** `PASS`.

## Compatibility with XYN v2.0

- **Ritsuka** controls task routing, approvals and synthesis; skills cannot create a rival controller.
- **Miori** owns design judgment, **Hibiki** implements approved frontend scope, **Suzune** addresses performance/a11y, **Ayumi** mobile conditions, **Rinne** QA all specialist outputs.
- User-approved `SOUL.md`/`ROLE.md`/`STYLE.md` and explicit task scope outrank third-party stylistic suggestions.
- Distinguish *installed*, *discoverable*, *loaded*, *invoked*, *verified*: each is a separate acceptance gate.
- Skill packages can contain executable scripts; use source review, pin/lock revisions, dry-run, backup and host-specific capability checks before installing. Installing into this hosted ChatGPT runtime cannot be assumed persistent or supported.

## Priority next decisions (only if/when moving to an installation project)

- Which **host/runtime and directory** should receive the Phase 1/2 skills (owner's Windows Hermes/AGY/Codex/IDE vs temporary sandbox)? Do not infer this from the phrase “harness lu”.
- Select the **single active design governor** for each UI task; determine whether Hallmark/Taste are idea generators or strict checks.
- Determine whether Superpowers is already installed; if yes, **skip duplicate** and decide Xyeena-vs-Superpowers workflow ownership before enabling.
- Confirm Superior Skills source identity separately.

## Public sources examined

- https://github.com/pbakaus/impeccable
- https://github.com/Nutlope/hallmark
- https://github.com/nextlevelbuilder/ui-ux-pro-max-skill
- https://github.com/Leonxlnx/taste-skill
- https://github.com/miqdadbadjuber/anti-slop
- https://github.com/greensock/gsap-skills
- https://github.com/google-labs-code/design.md
- https://github.com/VoltAgent/awesome-design-md
- https://github.com/obra/superpowers
- https://github.com/mattpocock/skills
- https://github.com/mattpocock/skills/blob/main/skills/productivity/handoff/SKILL.md
- https://github.com/DietrichGebert/ponytail
- https://github.com/JuliusBrussee/caveman
- https://github.com/anthropics/skills/blob/main/skills/webapp-testing/SKILL.md
- https://github.com/anthropics/skills/blob/main/skills/mcp-builder/SKILL.md
- https://github.com/rzqllh/xyeena
- https://github.com/rzqllh/SubagentBridge/releases/tag/v1.1.3
- https://github.com/kodekateam/superior-skills
