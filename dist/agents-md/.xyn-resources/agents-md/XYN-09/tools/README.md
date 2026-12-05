# Skill linter

`skill_lint.py` is an original XYN, standard-library-only structural checker for `SKILL.md`-style agent instruction files and any agent-consumed Markdown with YAML frontmatter. It runs fully offline and exits `0` (no errors), `1` (errors found) or `2` (unreadable or non-UTF-8 input). It judges structure only: it does not show that the instruction works. Behavioral proof is the evaluation procedure in `../WORKFLOW.md`, and independence is Rinne's review.

## What it checks

| Code | Severity | Detects |
|---|---|---|
| `FM-001` | error | Missing opening `---`, missing closing `---`, or a non-`key: value` frontmatter line |
| `NAME-001` | error | Missing frontmatter `name` |
| `NAME-002` | error | `name` not kebab-case (`[a-z0-9-]` segments) |
| `NAME-003` | error | `name` longer than 64 chars |
| `DESC-001` | error | Missing frontmatter `description` |
| `DESC-002` | error | Description names no trigger (`Use when …` / `Activate when …`) |
| `DESC-003` | warning | Description over 500 chars |
| `SIZE-001` | error | File over the byte budget (default 16384 bytes ≈ 4k tokens; configurable with `--max-bytes`) |
| `PLACE-001` | error | Inline filler: `TODO`/`TBD`/`XXX`/`FIXME`, `[fill in]`/`[insert …]`/`[your …]`/`[placeholder]`/`[todo]`, or `lorem ipsum` |
| `VOICE-001` | warning | Second-person (`you`/`your`/`yourself`) in the body after a `Route`/`Workflow`/`Procedure`/`Process`/`Steps` heading; prefer imperative |
| `LINK-001` | error | Relative Markdown link whose target file does not exist (anchors and `http(s)`/other schemes skipped) |
| `SEC-001` | error | Body has no headings |
| `SEC-002` | error | No heading containing `Route`, `Workflow`, `Procedure`, `Process` or `Step` |

Notes on scope: fenced code blocks are skipped for voice, placeholder and link checks (code may legitimately contain `TODO`). Inline code is skipped for voice and links. A placeholder check matches real markers, not the ordinary English word "placeholder", so a sentence about placeholders does not trip it.

## Usage

```
$env:PYTHONDONTWRITEBYTECODE=1
py -3.13 skill_lint.py <path.md>
py -3.13 skill_lint.py <path.md> --json
py -3.13 skill_lint.py <path.md> --max-bytes 8192
```

`--json` prints `{path, errors, warnings, findings:[{rule, severity, line, message}]}` and keeps the same exit codes.

## Fixtures

| File | Expected |
|---|---|
| `fixtures/clean.skill.md` | `PASS: 0 error(s), 0 warning(s)`, exit `0`; link to `fixture-policy.md` resolves |
| `fixtures/defective.skill.md` | `FAIL: 5 error(s), 2 warning(s)`, exit `1`; bad name, long description, over budget, `TODO`, broken `fixture-schema.json` link, `TBD`, second-person "You" |

`fixtures/fixture-policy.md` exists so the clean fixture's link resolves; it is data, not a skill.

Observed run (2026-11-30, `py -3.13`, `PYTHONDONTWRITEBYTECODE=1`), run from this directory:

```
PASS: 0 error(s), 0 warning(s) in fixtures\clean.skill.md
FAIL: 5 error(s), 2 warning(s) in fixtures\defective.skill.md
```

Full finding lines are reproduced in `../PROVENANCE.md`. Limits: the YAML parser handles top-level `key: value` scalars only; it will treat nested maps or lists as invalid lines. It validates presence and existence of files only, not link targets' content. It is not a substitute for the behavioral eval or for independent review.