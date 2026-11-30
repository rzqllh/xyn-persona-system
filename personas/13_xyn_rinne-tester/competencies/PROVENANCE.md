# Rinne competency provenance

The SKILL, WORKFLOW and the four reference documents are original XYN procedural synthesis. The pinned upstream texts below are integrated byte-exact under `upstream/` as decision-rule references. No upstream code runs at runtime; `tools/qa_report_lint.py` and its self-test depend only on the Python standard library.

Revision history:

| Revision | Change |
|---|---|
| rc1 (original) | `SKILL.md`, `strategy.md`, `evidence.md`, `example.md` at kit scaffold. |
| rc2 (this revision) | Rewrote `SKILL.md` into the standard route shape, added `WORKFLOW.md` and four deep references, integrated four pinned upstream skills byte-exact with their licenses, added the `tools/qa_report_lint.py` review validator with fixtures and a `unittest` suite, and refreshed this provenance file. `strategy.md`, `evidence.md` and `example.md` are retained unchanged. |

## Integrated upstream skills

| Source | Repo | Commit | License (legal file under `upstream/licenses/`) | Files integrated | Routed from |
|---|---|---|---|---|---|
| Superior testing | https://github.com/KodekaTeam/superior-skills.git | `b600920ec07a4f3f426405882c42f77d5c245ad9` | MIT (`superior-skills/LICENSE`, sha256 `3df07c0cd972317e4afdef8bd7abfffbbf6a50045d1912e6c8c022216d27b303`) | `upstream/skills/superior-testing/` (`SKILL.md`, `references/test-strategy-and-levels.md`, `references/reliable-test-design.md`) | [acceptance-to-test-matrix.md](acceptance-to-test-matrix.md) test-level choice; [failure-mode-coverage.md](failure-mode-coverage.md) reliability and flakiness. Also satisfies the runtime `superior-testing` on-demand skill. |
| Test-driven development | https://github.com/obra/superpowers.git | `22f0b463e7a5e579904dd6211a520321035526f7` | MIT (`superpowers/LICENSE`, sha256 `a37e0e9697144819e1d965176ac4ae5bc3fa02d11e7812036bbcadf6dafe2400`) | `upstream/skills/test-driven-development/` (`SKILL.md`, `writing-good-tests.md`) | [acceptance-to-test-matrix.md](acceptance-to-test-matrix.md): independent expectations, mutation question, behaviour-not-text, mock discipline. Reviewing a maker's tests against these rules. |
| Verification before completion | https://github.com/obra/superpowers.git | `22f0b463e7a5e579904dd6211a520321035526f7` | MIT (same `superpowers/LICENSE`) | `upstream/skills/verification-before-completion/SKILL.md` | [evidence-and-verdicts.md](evidence-and-verdicts.md) fresh-evidence and Observed-vs-Inference discipline; matches the persona `universal` skill. |
| Xyeena test | https://github.com/rzqllh/xyeena.git | `f4d80365f78b355c8bc59598af958ae6bbb38a1d` | MIT (`xyeena/LICENSE` `0a3002443f2f28fb518c3077b6ebaa91ebc9b34e91e8e850b8f05561eb8120ca`, `NOTICE.md` `28436acde719ada545ba17d3e9b6e342405e404534fbd44b187b87c78cb36ced`) | `upstream/skills/xyeena-test/` (`SKILL.md`, `references/procedure.md`, `capability.json`) | [acceptance-to-test-matrix.md](acceptance-to-test-matrix.md) RED/GREEN receipts and failure boundary; XYN governance's preferred `xyeena-test` skill for Rinne. |

Every integrated file is byte-identical to its pinned snapshot (verified by SHA-256 against repo-root `upstream/`; see Executed evidence). Integrated files count: 13 (9 skill files + 4 license files). Representative hashes: `superior-testing/SKILL.md` `b40a517a36336939a1d2b1f49c146d6120c81ff6af2b5fd69d884cd9ce295cfd`, `test-driven-development/writing-good-tests.md` `51471c853306ff92ca8bb41dcaea05f31c0e46b03651f8f3c99754b7172f4ae1`, `xyeena-test/references/procedure.md` `127de4cb9db91fb89f5178641fb9b5ef054d6ab50f2198586b80437d07a41604`, `verification-before-completion/SKILL.md` `2befe7fc55bcadaa3d97dd9e8efeb633d2561c0ebe74c5a8b17c4d9e7e4520b3`.

The upstream texts are reference methods, not evidence that a specific deliverable was verified.

## Considered and not integrated

- `xyeena-verify`: its claim-enumeration and VERIFIED/REVIEW_REQUIRED method is already carried by `verification-before-completion` (shipped) plus the verdict taxonomy in [evidence-and-verdicts.md](evidence-and-verdicts.md). Shipping it would add a second, overlapping "is it done" vocabulary without a new rule for QA review.
- `requesting-code-review`: its method is for the maker requesting review; Rinne's job is the review itself, already covered by [independent-review.md](independent-review.md) and the `receiving-code-review`/`superior-code-review` skills other personas own. Its dispatch-a-subagent mechanic conflicts with XYN's single-controller dispatch.
- `receiving-code-review`: the maker's side of feedback; not Rinne's accountable domain.
- `webapp-testing`: referenced in the original provenance and persona runtime skills, but not integrated here because it needs Playwright and a browser that are unavailable offline. Browser methodology remains in [strategy.md](strategy.md); mark browser results `NOT_TESTED` with `TOOL_UNAVAILABLE` when the runner is absent.

## Local tool

`tools/qa_report_lint.py` (sha256 `5bdbd47baddea2b684b001f06f3b62c2c912c4bcbaf416223316f4d1ef8478a4`) and `tools/test_qa_report_lint.py` (sha256 `57df3ddd64915d5b158195bbeb2138f47188bee03a3a262ed4f7612251b500e4`) are original XYN code. They parse only the review document and the declared evidence root, and never execute the deliverable. `tools/fixtures/clean_review.md` (`54e1579d0e2ef8459ed5171410056e56ca3476c1e2a8e607abb52255bfb489b9`) is valid; `tools/fixtures/defective_review.md` (`bd468e3566a952d3bfa2c2babd64c4d841d110a19595ad68b19729406a387265`) is invalid by design.

Original doc hashes for this revision: `SKILL.md` `981d0f980a1fc9cb3bca4e23705a6b2382f08b9a10a1143c76cd876b348c3c81`, `WORKFLOW.md` `eabcbc239841a0e3c373412995f3dd7566c0a60ba041c89d58d6c5e387075822`, `independent-review.md` `b130ec6deae9888a9ef78c990a4b728a3fa25a7dc75791901060cbee55c1004b`, `acceptance-to-test-matrix.md` `eaa83cb2d9c8749a326217c0aaa217e8aff8014f83ad095322af0f441a478946`, `failure-mode-coverage.md` `ad9ecc89b0173a7df5d90a5998f7ff8e1f081f788d86322f343f18d0e16eaa58`, `evidence-and-verdicts.md` `a5fd26ddb5a6939a35a69653b3ee5c2bef3e591d23916be7dce548cdae849b8a`, `tools/README.md` `82b6718ac22549bc09d3320beedcf98e204c3fc3dfa3e7feb35ec046f5df4b3a`.

## Executed evidence

Run offline on Python 3.13.13 from `personas/13_xyn_rinne-tester/competencies/` with `PYTHONDONTWRITEBYTECODE=1`. Source `upstream/` lives at the repository root; the target repo is `C:\Users\Hafizh Rizqullah\Documents\Code\_sandbox\persona-agent-project` on branch `portable/v3`.

Byte-exact check against repo-root `upstream/`:

```text
files=13 mismatches=0
```

Defective review (expected invalid):

```text
py -3.13 tools/qa_report_lint.py tools/fixtures/defective_review.md --evidence-root tools/fixtures
```

```text
review: tools\fixtures\defective_review.md
verdict: PASS  maker: 13_xyn_rinne-tester  reviewer: 13_xyn_rinne-tester  rows: 6
  [FAIL] row: line 19 criterion 'C4 the same behavior holds in isolated user scope': evidence '`evidence/missing_c4.log`' does not reference a file under C:\Users\Hafizh Rizqullah\Documents\Code\_sandbox\persona-agent-project\personas\13_xyn_rinne-tester\competencies\tools\fixtures or a recorded command output block
  [FAIL] row: line 20 criterion 'C5 concurrent installs do not duplicate the managed block': result '`OK`' is not one of PASS, FAIL, BLOCKED, NOT_TESTED
  [FAIL] row: line 21 criterion 'C6 a duplicate submit creates one reservation': evidence cell is empty
  [FAIL] rows-valid: lines with problems: [19, 20, 21]
  [FAIL] maker-checker: maker and reviewer are both '13_xyn_rinne-tester'
  [ok] verdict-present: verdict PASS
  [ok] verdict-consistent: all rows are PASS and the verdict is PASS
RESULT: INVALID
exit=1
```

Clean review (expected valid):

```text
py -3.13 tools/qa_report_lint.py tools/fixtures/clean_review.md --evidence-root tools/fixtures
```

```text
review: tools\fixtures\clean_review.md
verdict: PASS_WITH_LIMITATIONS  maker: 05_xyn_kanade-backend  reviewer: 13_xyn_rinne-tester  rows: 4
  [ok] rows-valid: all matrix rows are well formed
  [ok] maker-checker: maker and reviewer are different
  [ok] verdict-present: verdict PASS_WITH_LIMITATIONS
  [ok] verdict-consistent: any NOT_TESTED row rules out verdict PASS
RESULT: VALID
exit=0
```

Self-test:

```text
py -3.13 -m unittest tools/test_qa_report_lint.py -v
```

```text
test_absolute_evidence_path_fails (tools.test_qa_report_lint.ReviewCase.test_absolute_evidence_path_fails) ... ok
test_blocked_requires_blocked_or_limitations (tools.test_qa_report_lint.ReviewCase.test_blocked_requires_blocked_or_limitations) ... ok
test_clean_review_is_valid (tools.test_qa_report_lint.ReviewCase.test_clean_review_is_valid) ... ok
test_consistent_verdict_does_not_mask_a_broken_row (tools.test_qa_report_lint.ReviewCase.test_consistent_verdict_does_not_mask_a_broken_row) ... ok
test_empty_pass_evidence_fails (tools.test_qa_report_lint.ReviewCase.test_empty_pass_evidence_fails) ... ok
test_fenced_block_with_executed_output_satisfies_evidence (tools.test_qa_report_lint.ReviewCase.test_fenced_block_with_executed_output_satisfies_evidence) ... ok
test_inline_command_output_satisfies_evidence (tools.test_qa_report_lint.ReviewCase.test_inline_command_output_satisfies_evidence) ... ok
test_invalid_result_token_fails (tools.test_qa_report_lint.ReviewCase.test_invalid_result_token_fails) ... ok
test_maker_equals_reviewer_fails (tools.test_qa_report_lint.ReviewCase.test_maker_equals_reviewer_fails) ... ok
test_missing_test_column_fails (tools.test_qa_report_lint.ReviewCase.test_missing_test_column_fails) ... ok
test_missing_verdict_line_fails (tools.test_qa_report_lint.ReviewCase.test_missing_verdict_line_fails) ... ok
test_not_tested_rules_out_pass (tools.test_qa_report_lint.ReviewCase.test_not_tested_rules_out_pass) ... ok
test_table_inside_fence_is_not_parsed (tools.test_qa_report_lint.ReviewCase.test_table_inside_fence_is_not_parsed) ... ok
test_unresolved_evidence_fails (tools.test_qa_report_lint.ReviewCase.test_unresolved_evidence_fails) ... ok
test_verdict_fail_required_when_row_fails (tools.test_qa_report_lint.ReviewCase.test_verdict_fail_required_when_row_fails) ... ok

----------------------------------------------------------------------
Ran 15 tests in 0.106s

OK
```