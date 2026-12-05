# Fuyuka competency provenance

`SKILL.md`, `WORKFLOW.md`, the reference docs under `references/`, `tools/` and the fixtures are original XYN procedural synthesis. The pinned upstream texts below are integrated byte-exact under `upstream/` as decision-rule references only. Nothing upstream runs at runtime; `tools/evidence_ledger.py` depends only on the Python standard library. Revisions come from `upstream/sources.lock.json` and hashes from `upstream/manifest.json`.

The portable runtime also includes a selected Huashu Design reference under `references/huashu-design/`: `SKILL.md`, `package.json`, and `LICENSE`. These three small files are byte-identical to the pinned selection at `59065698ad63f87ea1532c126c87f488d4f93fd6`, with SHA-256 values recorded in `source-record.json`. The Huashu software is MIT licensed. No unselected package data, scripts, or example assets are included. The selection provides audit evidence for the XYN-03 evaluation case and is not a runtime dependency.

| Source | Repository | Revision | License (legal file under `upstream/licenses/`) | Files integrated | How used |
|---|---|---|---|---|---|
| Xyeena | https://github.com/rzqllh/xyeena.git | `f4d80365f78b355c8bc59598af958ae6bbb38a1d` | MIT + NOTICE (`xyeena/LICENSE` sha256 `0a3002443f2f28fb518c3077b6ebaa91ebc9b34e91e8e850b8f05561eb8120ca`, `NOTICE.md` `28436acde719ada545ba17d3e9b6e342405e404534fbd44b187b87c78cb36ced`) | `upstream/skills/xyeena-research/` (SKILL, capability.json, references/procedure.md) | Falsifiable questions ranked by decision impact; pinned-SHA/source distinction (README vs implementation vs tests); license audit before copying; "absence of contrary data is not proof"; `BLOCKED`/`UNKNOWN` recovery branches and result envelope |
| Matt Pocock Skills | https://github.com/mattpocock/skills.git | `5863806dd4e15c63174bee4e7515a4256792ecfa` | MIT (`mattpocock-skills/LICENSE` sha256 `0e7ac423bf2c6e223b7c5b156f8cf72da49d748e56a1641402c31f22ad07dbb5`) | `upstream/skills/research/` (SKILL, agents/openai.yaml) | Follow every claim back to the source that owns it; primary sources over secondary write-ups; one Markdown note per question with per-claim citations |
| Superpowers | https://github.com/obra/superpowers.git | `22f0b463e7a5e579904dd6211a520321035526f7` | MIT (`superpowers/LICENSE` sha256 `a37e0e9697144819e1d965176ac4ae5bc3fa02d11e7812036bbcadf6dafe2400`) | `upstream/skills/brainstorming/` (SKILL, builder-check-prompt.md, visual-companion.md, scripts/*) | Look-before-asking (read context before asking), read-before-believing (confirm before building on a spec), and the unbuilt `spike` distinction for feasibility probes. Wrapper scripts are inert reference text and never executed |

Every integrated file is byte-identical to its snapshot under `upstream/` (SHA-256 checked). Representative hashes: `xyeena-research/SKILL.md` `af01e714fbaa3ed99b27c030fa4b3ebf8f861ed3859f8228a8ceb8433a588c8a`, `xyeena-research/references/procedure.md` `05c922434c77224e78d31870d050973a1c562f77318c1eac6e0dd6fa902b1e21`, `research/SKILL.md` `1f629e18ab899412683bc6a1c4efb4339999e27c2fdac328f26ee10a8c031d33`, `research/agents/openai.yaml` `9b4c470d63221c1f68f22df70b83e2f12401b317babe0d1b7b5f24a974474d0d`, `brainstorming/SKILL.md` `2c9ca71f94886f9ca9f4aef055f7cafb3e1a9bdf3aeebf8f4cb547c69405d207`. Run `py -3.13 tools/maintenance/upstream.py check` from the repo root to confirm the central snapshot.

## Considered and not integrated

- `superior-logic` (plus its `references/contract-evolution-and-workflows.md`): not routed for this kit. Fuyuka's research questions may touch a contract or version boundary, but the contract-evolution judgment belongs to the domain lead (Kanade/Yukari). `SKILL.md` points to it only for that conditional case; its body was not shipped.
- `no-ai-slop`: not vendored in this kit and not present under `repo-root/upstream/skills/`; not invented or copied. Copy hygiene sits with the owner-facing controller and `antislop` universal skill.
- `grilling`, `deep-research`, `research-synthesis` (named in `runtime.json` skills, not present under `upstream/skills/`): not vendored because no snapshot exists. Their intent is covered by `xyeena-research`, `research` and the original `WORKFLOW.md`.
- `investigate-first` (on-demand in `runtime.json`): referenced for new unverified technical claims, not shipped; the method needs no body beyond `WORKFLOW.md` phases 3-4.

## Local tool

`tools/evidence_ledger.py` is original XYN code (sha256 `e668b635e6358b1078fe84d80e0731856fb958c041f4480aac1a3fbddc391f51`). It checks claim/source structure, labels, declared conflicts and the primary-vs-secondary rule; it does not judge whether a source supports a claim. Determinism and fixtures are documented in [tools/README.md](tools/README.md). Fixtures are fictional and demonstrate the checker on clean and degraded cases; they are not evidence about any real project.

All integrated and local content here is for XYN's own agent use. The upstream licenses and the Xyeena `NOTICE.md` are preserved alongside the copied text; comply with them before redistributing this directory.

## Executed evidence

Run from `personas/03_xyn_fuyuka-researcher/competencies/tools/fixtures/` with `PYTHONDONTWRITEBYTECODE=1`, on Python 3.13, fully offline, standard library only.

Clean fixture, `CLAIM:` blocks with an in-file Markdown ledger:

```text
py -3.13 ../evidence_ledger.py fonts-privacy.clean.md --ledger fonts-privacy.clean.md
PASS: 0 error(s), 0 warning(s) (4 claim(s), 4 source(s), 1 contradiction(s)) note=fonts-privacy.clean.md ledger=fonts-privacy.clean.md
```

Exit status `0`.

Clean fixture, claims table and contradiction table with a JSON ledger:

```text
py -3.13 ../evidence_ledger.py toolkitx.table-clean.md --ledger toolkitx.ledger-clean.json
PASS: 0 error(s), 0 warning(s) (3 claim(s), 2 source(s), 1 contradiction(s)) note=toolkitx.table-clean.md ledger=toolkitx.ledger-clean.json
```

Exit status `0`.

Defective fixture (every error code plus the five warnings):

```text
py -3.13 ../evidence_ledger.py toolkitx.note-defects.md --ledger toolkitx.ledger-defects.json
FAIL: 10 error(s), 7 warning(s) (6 claim(s), 5 source(s), 2 contradiction(s)) note=toolkitx.note-defects.md ledger=toolkitx.ledger-defects.json
  [ERROR] SRC-001 source S-03: type must be primary/secondary; got 'vendor-whitepaper'
  [ERROR] SRC-004 source S-03: missing locator (URL or resolvable path/commit/anchor)
  [ERROR] SRC-003 source S-04: missing or malformed date (expected a date like YYYY-MM-DD)
  [ERROR] SRC-002 source S-01: duplicate source id
  [ERROR] CLAIM-006 C-01: Observed claim needs a direct locator
  [ERROR] CLAIM-003 C-02: references unknown source 'S-99'
  [ERROR] CLAIM-004 C-02: confidence must be one of high, medium, low, unknown; got 'certain'
  [ERROR] CLAIM-005 C-02: state must be Observed/Inference/Proposal/Unknown; got 'Definitely'
  [ERROR] CONTRA-001 K-02: contradiction must name exactly two claim ids
  [ERROR] CONTRA-002 K-03: status must be 'open' or 'resolved'; got 'pending'
  [WARNING] PRIMARY-EXISTS C-01: supported only by secondary sources while primary sources exist; cite the primary or justify the secondary as the owning source
  [WARNING] PRIMARY-EXISTS C-04: supported only by secondary sources while primary sources exist; cite the primary or justify the secondary as the owning source
  [WARNING] CLAIM-009 C-05: Observed locator 'whitepaper' is not a resolvable path/URL/anchor
  [WARNING] CLAIM-007 C-05: high confidence on a time-sensitive claim without a date/version in the text
  [WARNING] CLAIM-010 C-06: Unknown claim carries confidence 'high'; expect 'unknown'
  [WARNING] PRIMARY-EXISTS C-06: supported only by secondary sources while primary sources exist; cite the primary or justify the secondary as the owning source
  [WARNING] CONTRA-005 C-03, C-04: claims contradict each other but no contradiction record declares the conflict
```

Exit status `1`.

`--json` on the clean fixture:

```text
py -3.13 ../evidence_ledger.py fonts-privacy.clean.md --ledger fonts-privacy.clean.md --json
{
  "counts": {
    "claims": 4,
    "contradictions": 1,
    "sources": 4
  },
  "errors": [],
  "ledger": "fonts-privacy.clean.md",
  "note": "fonts-privacy.clean.md",
  "pass": true,
  "warnings": []
}
```

Exit status `0`. An unreadable ledger (`--ledger missing.json`) prints `ERROR: missing.json: cannot read: ...` (or `{"error": ...}` with `--json`) and exits `2`; a note with no claims exits `2`.

`CONTRA-004` (open contradiction without a discriminating test) was separately observed firing on a one-block probe; it is not part of the defective fixture.

Byte-exact upstream copy (walk `competencies/upstream/`, compare each file to repo-root `upstream/<relative path>` by SHA-256):

```text
names = [os.path.join(d, f) for d, _, fs in os.walk('upstream') for f in fs]
top = os.path.abspath(os.path.join('..', '..', '..'))
bad = [n for n in names if not os.path.isfile(os.path.join(top, 'upstream', os.path.relpath(n, 'upstream'))) or h(n) != h(os.path.join(top, 'upstream', os.path.relpath(n, 'upstream')))]
print('files=%d mismatches=%d' % (len(names), len(bad)))
files=17 mismatches=0
```

Exit status `0`. The walk reports 17 files: `skills/xyeena-research/` (3), `skills/research/` (2), `skills/brainstorming/` (8: SKILL, builder-check-prompt.md, visual-companion.md, scripts/* x5), `licenses/xyeena/LICENSE`, `licenses/xyeena/NOTICE.md`, `licenses/mattpocock-skills/LICENSE`, `licenses/superpowers/LICENSE` (4). The walk confirms the total; the per-folder split is enumerated from the copy listing. Representative SHA-256 values match `upstream/manifest.json` exactly (listed above).

Evidence limits: the checker validates structure and labels only. It does not judge whether a quote supports a claim, does not fetch locators, and the fixtures are fictional. The central `py -3.13 tools/maintenance/upstream.py check` fails on a pre-existing untracked `upstream/licenses/ui-styling/LICENSE.txt` left by an unrelated persona; that path is outside this kit and was not modified.

## Portable runtime selection

The portable generator retains the root `upstream/` tree for maintenance and copies only the upstream method files explicitly routed by this competency, their linked Markdown references within the same skill, and the source license attribution. These selected resources are byte-identical to the central snapshot. The remaining competency-local upstream tree is maintenance provenance and is not bundled.
