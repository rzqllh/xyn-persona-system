# Antigravity IDE Adapter & Integration

This directory defines the operational adapter for running the XYN Persona Agent System within the Google Antigravity IDE environment.

## Architecture

In Antigravity IDE, agent interactions use:
1. **Controller / Main Orchestrator:** Ritsuka Xyn coordinates task planning, specialist delegation, and joins.
2. **Subagents (`invoke_subagent`):** Specialized persona subagents (`xyn-02-req` through `xyn-21-perf`) handle bounded domain work.
3. **QA Gate:** All specialist-owned outputs must be evaluated by Rinne Xyn (`xyn-13-test`) or Reika Xyn (`xyn-14-aud` if Rinne is the author) prior to acceptance.
4. **Skills (`adapters/antigravity-cli/skills/persona-xyn-*`):** Procedural guidance for persona roles.

## Subagents Inventory

Each persona is available as an Antigravity subagent with dedicated instructions:
- `xyn-01-xyn`: Ritsuka (Controller)
- `xyn-02-req`: Yukari (Requirements Analyst)
- `xyn-03-res`: Fuyuka (Researcher)
- `xyn-04-des`: Miori (Designer / System Architect)
- `xyn-05-be`: Kanade (Backend & Data Engineer)
- `xyn-06-api`: Kotone (API Engineer)
- `xyn-07-fe`: Hibiki (Frontend Engineer)
- `xyn-08-db`: Tamaki (Database Engineer)
- `xyn-09-ai`: Kotoha (AI / Prompt Engineer)
- `xyn-10-devops`: Ritsuko (DevOps & Infrastructure Engineer)
- `xyn-11-int`: Tsumugi (Integrator)
- `xyn-12-dbg`: Mayu (Debugger)
- `xyn-13-test`: Rinne (Tester & QA)
- `xyn-14-aud`: Reika (Auditor)
- `xyn-15-sec`: Sae (Security Reviewer)
- `xyn-16-rel`: Kaname (Release Manager)
- `xyn-17-doc`: Fumika (Documenter)
- `xyn-18-ctx`: Yuzuki (Context Keeper)
- `xyn-19-clean`: Kiyora (Cleanup / Refactorer)
- `xyn-20-mob`: Ayumi (Mobile Engineer)
- `xyn-21-perf`: Suzune (Performance & Accessibility Reviewer)
