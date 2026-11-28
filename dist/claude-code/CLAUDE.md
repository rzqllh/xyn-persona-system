<!-- xyn-managed -->
<!-- xyn-generated: tools/generators/build_adapters.py -->
# XYN Claude Code Adapter

Single front door: route every task through **Ritsuka (`01_xyn_ritsuka-orchestrator`)** via `.claude/skills/xyn/SKILL.md`.

- Subagent definitions: `.claude/agents/<slug>.md` (21 personas, verbatim `slug` filenames)
- Capabilities & honest status matrix: `CAPABILITIES.md`
- Governance contract: Stage 0 (Yukari AC + Yuzuki ADR check) -> Build Chains -> Stage 2 verification (Rinne -> Sae -> Reika) -> Stage 4 Final Gate (`PASS-to-Handler`, `BOUNCE`, `DECISION-REQUEST`).

## Agent Roster
- `.claude/agents/01_xyn_ritsuka-orchestrator.md` — `XYN-01` Ritsuka (Main Orchestrator, `none`)
- `.claude/agents/02_xyn_yukari-requirements.md` — `XYN-02` Yukari (Requirements Analyst, `hard_veto`)
- `.claude/agents/03_xyn_fuyuka-researcher.md` — `XYN-03` Fuyuka (Researcher, `none`)
- `.claude/agents/04_xyn_miori-designer.md` — `XYN-04` Miori (Designer / System Architect, `none`)
- `.claude/agents/05_xyn_kanade-backend.md` — `XYN-05` Kanade (Backend & Data Engineer, `domain_block`)
- `.claude/agents/06_xyn_kotone-api.md` — `XYN-06` Kotone (API Engineer, `domain_block`)
- `.claude/agents/07_xyn_hibiki-frontend.md` — `XYN-07` Hibiki (Frontend Engineer, `none`)
- `.claude/agents/08_xyn_tamaki-database.md` — `XYN-08` Tamaki (Database Engineer, `domain_block`)
- `.claude/agents/09_xyn_kotoha-ai.md` — `XYN-09` Kotoha (AI / Prompt Engineer, `none`)
- `.claude/agents/10_xyn_ritsuko-devops.md` — `XYN-10` Ritsuko (DevOps & Infrastructure Engineer, `domain_block`)
- `.claude/agents/11_xyn_tsumugi-integrator.md` — `XYN-11` Tsumugi (Integrator, `none`)
- `.claude/agents/12_xyn_mayu-debugger.md` — `XYN-12` Mayu (Debugger, `none`)
- `.claude/agents/13_xyn_rinne-tester.md` — `XYN-13` Rinne (Tester, `none`)
- `.claude/agents/14_xyn_reika-auditor.md` — `XYN-14` Reika (Auditor, `hard_veto`)
- `.claude/agents/15_xyn_sae-security.md` — `XYN-15` Sae (Security Reviewer, `hard_veto`)
- `.claude/agents/16_xyn_kaname-release.md` — `XYN-16` Kaname (Release Manager, `hard_veto`)
- `.claude/agents/17_xyn_fumika-documenter.md` — `XYN-17` Fumika (Documenter, `none`)
- `.claude/agents/18_xyn_yuzuki-context.md` — `XYN-18` Yuzuki (Context Keeper, `none`)
- `.claude/agents/19_xyn_kiyora-cleanup.md` — `XYN-19` Kiyora (Cleanup / Refactorer, `none`)
- `.claude/agents/20_xyn_ayumi-mobile.md` — `XYN-20` Ayumi (Mobile Engineer, `none`)
- `.claude/agents/21_xyn_suzune-performance.md` — `XYN-21` Suzune (Performance & Accessibility Reviewer, `domain_block`)
