# OpenAPI contract linter

`openapi_lint.py` is an original XYN, standard-library-only structural checker for OpenAPI 3.x contract documents. It runs fully offline, makes no network calls and imports nothing outside the Python standard library. It exits `0` (no errors), `1` (errors found) or `2` (unreadable or unparsable input).

It checks structure only. A clean run never proves correctness, authorization, semantics or runtime behavior, and it does not replace Spectral, contract tests or Rinne's review. If it cannot run, report `TOOL_UNAVAILABLE`, never `PASS`.

## Input

**JSON only.** The Python standard library has no YAML parser and this kit forbids third-party dependencies, so `openapi_lint.py` does not read YAML. A `.yaml`/`.yml` input exits `2` with an explanatory message. Convert the YAML spec to JSON with the project's existing tooling (for example the same generator that feeds Prism/Spectral) before running the linter, or report `TOOL_UNAVAILABLE`. The document must declare `openapi: 3.x`.

## Rules

| Code | Severity | Detects |
|---|---|---|
| `DOC-001` | error | missing/non-3.x `openapi` version, or root not a JSON object |
| `DOC-002` | error | document declares no `paths` |
| `PATH-001` | error | path item is not an object |
| `PATH-004` | error | two paths with the same shape (`/a/{x}` and `/a/{y}`) |
| `OP-001` | error | operation is not an object |
| `OP-002` | error | missing `operationId` |
| `OP-003` | error | duplicate `operationId` |
| `PARAM-001` | error | path template parameter not declared in the operation `parameters` (operation- or path-level) |
| `PARAM-002` | error | path parameter without `required: true` |
| `RESP-001` | error | operation declares no responses |
| `RESP-002` | error | no `4xx` and no `default` error response |
| `RESP-003` | error | error response (`4xx`/`default`) has no schema |
| `ERR-001` | error | error response does not reference the shared error schema |
| `ERR-003` | error | no shared error schema (object with `code` and `message` properties), or it does not mark them `required` |
| `IDEM-001` | error | `x-requires-idempotency: true` on `POST`/`PUT`/`PATCH`/`DELETE` but no idempotency header parameter (default `Idempotency-Key`, override with `x-idempotency-header`) |
| `NULLABLE-001` | error | `nullable: true` without a sibling `type` (and without `$ref`/composition) |
| `REF-001` | error | local `$ref` (`#/...`) pointing to a missing component |

The shared error schema is any object under `components/schemas` that has `type: object` and both `code` and `message` properties. Error responses must `$ref` one of those schemas directly.

## Usage

```
$env:PYTHONDONTWRITEBYTECODE=1
py -3.13 openapi_lint.py fixtures/billing-api.clean.json
py -3.13 openapi_lint.py fixtures/billing-api.defects.json --json
```

`--json` prints one object: `{"path", "openapi", "errors", "warnings", "findings": [{"rule", "severity", "where", "message"}]}`.

## Fixtures

| File | Expected |
|---|---|
| `fixtures/billing-api.clean.json` | `PASS: 0 error(s), 0 warning(s)`, exit `0` |
| `fixtures/billing-api.defects.json` | `FAIL: 13 error(s)`, exit `1`; missing error response, inline non-shared error body, missing idempotency header on `POST` and `PATCH`, duplicate `operationId`, non-required path parameter, missing `operationId`, undeclared `{invoiceId}`, two dangling `$ref`, two `nullable` without `type` |

Observed run (2026-11-30, `py -3.13 openapi_lint.py`, from this directory):

```
PASS: 0 error(s), 0 warning(s) in fixtures/billing-api.clean.json
FAIL: 13 error(s), 0 warning(s) in fixtures/billing-api.defects.json
```

Tool, fixture and helper hashes are recorded in the competency [Provenance](../PROVENANCE.md).

## Limits

- JSON only; no YAML, no `$ref` resolution across files, no remote `$ref` fetch.
- No semantic checks: it cannot tell whether a status code, permission requirement or pagination order was chosen correctly.
- `x-requires-idempotency` and `x-idempotency-header` are XYN conventions, not OpenAPI standards; declare them in the spec description.
- `oneOf`/`anyOf` error variants are accepted only through the single shared schema reference; union-typed error bodies are reported as not shared.
- It has no rule for `additionalProperties`, defaults or enum openness; those are review items in [error-contract-and-validation.md](../references/error-contract-and-validation.md) and [compatibility-and-versioning.md](../references/compatibility-and-versioning.md).