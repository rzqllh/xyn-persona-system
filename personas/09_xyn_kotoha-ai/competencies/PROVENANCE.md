# Kotoha competency provenance

`SKILL.md`, `WORKFLOW.md` and the reference docs under `references/` are original XYN procedural synthesis. The pinned upstream texts below are integrated byte-exact under `upstream/` as decision-rule references only. Nothing upstream runs at runtime; `tools/skill_lint.py` depends only on the Python standard library and makes no network calls. Revisions come from `upstream/sources.lock.json` and `upstream/manifest.json`.

## Upstream sources

| Source | Repository | Revision (`sources.lock.json`) | License (legal file under `upstream/licenses/`) | Files integrated | How used |
|---|---|---|---|---|---|
| Superpowers | https://github.com/obra/superpowers.git | `22f0b463e7a5e579904dd6211a520321035526f7` | MIT (`superpowers/LICENSE` sha256 `a37e0e9697144819e1d965176ac4ae5bc3fa02d11e7812036bbcadf6dafe2400`) | `upstream/skills/writing-skills/` (SKILL.md, references/discovery.md, testing-skills-with-subagents.md, CLAUDE_MD_TESTING.md, bulletproofing.md, anthropic-best-practices.md), `upstream/skills/brainstorming/SKILL.md` | Skill-TDD (baseline failure before writing, pressure scenarios, loophole closing) applied to prompts and eval cases; progressive-disclosure/description guidance; design-approach gate before building model behavior |
| Matt Pocock Skills | https://github.com/mattpocock/skills.git | `5863806dd4e15c63174bee4e7515a4256792ecfa` | MIT (`mattpocock-skills/LICENSE` sha256 `0e7ac423bf2c6e223b7c5b156f8cf72da49d748e56a1641402c31f22ad07dbb5`) | `upstream/skills/writing-for-agents/` (SKILL.md, SKILL-MECHANICS.md) | Context pointers, two loads (context vs cognitive), information hierarchy, leading words, negation trap, invocation choice and router skills for agent instructions |
| Anthropic Skills | https://github.com/anthropics/skills.git | `e4bb5d960d87126ff3b3a8af1a104b7db67560ba` | Apache-2.0 for `mcp-builder` (`anthropic-skills/mcp-builder/LICENSE.txt` sha256 `bc6b3af2f331cbc7fb0da1344efb2cbe5877a31498b4d70dbc7000f3405a1362`) | `upstream/skills/mcp-builder/` (SKILL.md, reference/mcp_best_practices.md, reference/evaluation.md, reference/node_mcp_server_v2.md, reference/python_mcp_server.md, scripts/example_evaluation.xml) | Tool naming, annotations (hints not guarantees), pagination, actionable errors, least-privilege/input validation; single-verifiable-answer, stable, complex eval questions |
| Xyeena | https://github.com/rzqllh/xyeena.git | `f4d80365f78b355c8bc59598af958ae6bbb38a1d` | MIT + NOTICE (`xyeena/LICENSE` sha256 `0a3002443f2f28fb518c3077b6ebaa91ebc9b34e91e8e850b8f05561eb8120ca`, `xyeena/NOTICE.md` sha256 `28436acde719ada545ba17d3e9b6e342405e404534fbd44b187b87c78cb36ced`) | `upstream/skills/xyeena-skillcraft/` (SKILL.md, capability.json, references/procedure.md) | Skill lifecycle (discover → bound → execute → validate → close), result envelope, red-team bypass patterns, `STRUCTURE_VALID` vs `BEHAVIOR_VERIFIED`/`HOST_VERIFIED` boundary |

Every integrated file is byte-identical to its snapshot under `upstream/` (SHA-256 checked: 18 skill files and 5 legal files, 0 mismatches on 2026-11-30). Representative hashes: `writing-skills/SKILL.md` `8cb3ac68c6d8c4bb46886b998b09af7989643cab8bd0e46ee86dd62e64546bbe`, `writing-skills/references/anthropic-best-practices.md` `217629b356c09c9bd11017c9788e8fc654ca1b32c92d4a51cd490e16dd65e59a`, `writing-skills/references/discovery.md` `c6bbc74af3be90f693f7cbc986af6fa94e8df75f65109b52e96032587f5b92af`, `writing-skills/references/testing-skills-with-subagents.md` `ed8a6862c085900135962390530d9dc7637ad6d650b4324ce3b051287a5c3f22`, `writing-for-agents/SKILL.md` `551adca942227b44192edba88acd4e8db911f0121ce58ad16944ccf6a896a74a`, `writing-for-agents/SKILL-MECHANICS.md` `c768e6307c7c10728c401c213f2c4ba71c542127eeb7ad2956aabd15a0fa0059`, `mcp-builder/SKILL.md` `b483b56d6673134497e45489c317f26ae0f1429c194db0297e43073e17e6748c`, `mcp-builder/reference/evaluation.md` `8c99479f8a2d22a636c38e274537aac3610879e26f34e0709825077c4576f427`, `brainstorming/SKILL.md` `2c9ca71f94886f9ca9f4aef055f7cafb3e1a9bdf3aeebf8f4cb547c69405d207`, `xyeena-skillcraft/SKILL.md` `44d65fed973e86bb9d488a10840de65d920507666d7d869aa87df17bd8c1b09c`. These match the hashes recorded in `upstream/manifest.json` for the same paths. Re-run `py -3.13 tools/maintenance/upstream.py check` to confirm the central snapshot.

## Path and link notes

- `mcp-builder/SKILL.md` line 244 links `./reference/node_mcp_server.md` (SDK v1 guide). That file is not shipped here: v2 is the current guide, and the v1 file is large reference not routed to by this kit. The broken link is left in place to keep the file byte-exact rather than text-edited; read v1 material from the central `upstream/` snapshot if ever needed.
- `writing-skills/SKILL.md` links `../using-superpowers/...` (excluded from the snapshot) and `../test-driven-development` context; those pointers assume the full Superpowers bundle and are not resolvable inside this kit. They are read as provenance, not as local navigation.
- `mcp-builder/reference/node_mcp_server_v2.md` originally linked `./reference/...` from inside `reference/` (a self-relative path that resolved to `reference/reference/`). The copy is byte-identical to source; read its internal reference links relative to the skill root, not to the file.

## Considered and not integrated

- `brainstorming/visual-companion.md` and `brainstorming/scripts/*`: a browser-based visual companion with a local Node server; not used by prompt/agent instruction work and not routed to. Only `SKILL.md` is shipped.
- `mcp-builder/reference/node_mcp_server.md` (v1 SDK guide), `scripts/evaluation.py`, `scripts/connections.py`, `requirements.txt`: framework-specific v1 and runtime scripts; this kit does not ship an MCP server or run upstream code. `example_evaluation.xml` is kept as a format example only.
- `writing-skills/render-graphs.js`, `references/flowcharts.md`, `references/graphviz-conventions.dot`, `references/persuasion-principles.md`: flowchart rendering and persuasion research are not routed decisions for this kit; skipped to avoid shipping unread bodies.
- Framework skill bodies `writing-plans`, `superior-testing`, `test-driven-development`, `antislop*`: owned by other personas or the universal layer. Borrowed only as method in `WORKFLOW.md`; not redistributed here.

## Research citations (not redistributed)

Earlier manifest research associations for XYN-09: `anthropic-skills` `e4bb5d960d87126ff3b3a8af1a104b7db67560ba` (now partially integrated as `mcp-builder`), `promptfoo` `42ee857e75b63b8423b58beaa24ba0bc9f07602c` (MIT root notice, `upstream/licenses/promptfoo/LICENSE`; informed fixture-grid/regression comparison; no promptfoo files shipped), `openai/openai-cookbook` (MIT; structured-output/eval patterns; research metadata only, no snapshot in `upstream/`). These are citations, not evidence that this kit was run against them.

## Local tool

`tools/skill_lint.py` is original XYN code, Python standard library only (sha256 `e43c7a7fc08f320092f6e6c793a7212f4387f2d3582a7b14c522411f4805e5b4`). Its rules and fixtures are documented in [tools/README.md](tools/README.md). Fixture hashes: `fixtures/clean.skill.md` `5948ffe709022c2b34f3fee84a3f5edf7522888932fe6ec34e2dc137fac7a2d3`, `fixtures/defective.skill.md` `5a4acb1ea4de78118c94fe637b1192871b789633298403cbdd7673c2a8fa3b42`, `fixtures/fixture-policy.md` `0928d354cfb9160e9b43dff7779f44ac86380258645a6158d1b6a55faecbfdd1`. The fixtures are fictional; the linter proves format, not that any prompt works.

Observed run (2026-11-30, `py -3.13`, `PYTHONDONTWRITEBYTECODE=1`, run from `tools/`):

```
PASS: 0 error(s), 0 warning(s) in fixtures\clean.skill.md
FAIL: 5 error(s), 2 warning(s) in fixtures\defective.skill.md
```

`defective.skill.md` findings: `NAME-002` bad name `Bad_Fixture Skill`; `DESC-003` description 1239 chars; `SIZE-001` 21866 bytes over the 16384-byte budget; `PLACE-001` `TODO` (line 4); `LINK-001` broken `fixture-schema.json`; `PLACE-001` `TBD` (line 8); `VOICE-001` second-person `You` (line 8).

All integrated and local content here is for XYN's own agent use. The upstream licenses and the Xyeena `NOTICE.md` are preserved alongside the copied text; comply with them before redistributing this directory.

## Portable runtime selection

The portable generator retains the root `upstream/` tree for maintenance and copies only the upstream method files explicitly routed by this competency, their linked Markdown references within the same skill, and the source license attribution. These selected resources are byte-identical to the central snapshot. The remaining competency-local upstream tree is maintenance provenance and is not bundled.
