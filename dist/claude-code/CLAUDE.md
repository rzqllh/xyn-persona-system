<!-- xyn-managed -->
<!-- xyn-generated: tools/generators/build_adapters.py -->
# XYN Claude Code Adapter

Route every task through **Ritsuka (`ritsuka`, `XYN-01`)** via `.claude/skills/xyn/SKILL.md`.

- Subagent definitions: `.claude/agents/<slug>.md` (21 personas, verbatim `slug` filenames)
- Capabilities & honest status matrix: `CAPABILITIES.md`
- Follow `GLOSSARY.md` for colloquial Indonesian dev intent (`nyalain`/`idupin`/`nyalahin`/`gas` + launcher = RUN/START, `alamat`/`url`/`port` = network URL `http://localhost:<port>`, anti-unsolicited lecture).
- Governance contract: Stage 0 (Yukari AC + Yuzuki ADR check) -> Build Chains -> Stage 2 verification (Rinne -> Sae -> Reika) -> Stage 4 Final Gate (`PASS-to-Handler`, `BOUNCE`, `DECISION-REQUEST`).

## Agent Roster
- `ritsuka` / `XYN-01` → `.claude/agents/01_xyn_ritsuka-orchestrator.md` (Main Orchestrator, `none`)
- `yukari` / `XYN-02` → `.claude/agents/02_xyn_yukari-requirements.md` (Requirements Analyst, `hard_veto`)
- `fuyuka` / `XYN-03` → `.claude/agents/03_xyn_fuyuka-researcher.md` (Researcher, `none`)
- `miori` / `XYN-04` → `.claude/agents/04_xyn_miori-designer.md` (Designer / System Architect, `none`)
- `kanade` / `XYN-05` → `.claude/agents/05_xyn_kanade-backend.md` (Backend & Data Engineer, `domain_block`)
- `kotone` / `XYN-06` → `.claude/agents/06_xyn_kotone-api.md` (API Engineer, `domain_block`)
- `hibiki` / `XYN-07` → `.claude/agents/07_xyn_hibiki-frontend.md` (Frontend Engineer, `none`)
- `tamaki` / `XYN-08` → `.claude/agents/08_xyn_tamaki-database.md` (Database Engineer, `domain_block`)
- `kotoha` / `XYN-09` → `.claude/agents/09_xyn_kotoha-ai.md` (AI / Prompt Engineer, `none`)
- `ritsuko` / `XYN-10` → `.claude/agents/10_xyn_ritsuko-devops.md` (DevOps & Infrastructure Engineer, `domain_block`)
- `tsumugi` / `XYN-11` → `.claude/agents/11_xyn_tsumugi-integrator.md` (Integrator, `none`)
- `mayu` / `XYN-12` → `.claude/agents/12_xyn_mayu-debugger.md` (Debugger, `none`)
- `rinne` / `XYN-13` → `.claude/agents/13_xyn_rinne-tester.md` (Tester, `none`)
- `reika` / `XYN-14` → `.claude/agents/14_xyn_reika-auditor.md` (Auditor, `hard_veto`)
- `sae` / `XYN-15` → `.claude/agents/15_xyn_sae-security.md` (Security Reviewer, `hard_veto`)
- `kaname` / `XYN-16` → `.claude/agents/16_xyn_kaname-release.md` (Release Manager, `hard_veto`)
- `fumika` / `XYN-17` → `.claude/agents/17_xyn_fumika-documenter.md` (Documenter, `none`)
- `yuzuki` / `XYN-18` → `.claude/agents/18_xyn_yuzuki-context.md` (Context Keeper, `none`)
- `kiyora` / `XYN-19` → `.claude/agents/19_xyn_kiyora-cleanup.md` (Cleanup / Refactorer, `none`)
- `ayumi` / `XYN-20` → `.claude/agents/20_xyn_ayumi-mobile.md` (Mobile Engineer, `none`)
- `suzune` / `XYN-21` → `.claude/agents/21_xyn_suzune-performance.md` (Performance & Accessibility Reviewer, `domain_block`)
