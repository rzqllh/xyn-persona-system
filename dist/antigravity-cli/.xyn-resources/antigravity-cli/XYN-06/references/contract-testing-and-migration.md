# Contract testing and migration

Use when proving a contract change with evidence, generating or updating a client, or running a deprecation cycle.

## Evidence ladder

| Level | Proves | Does not prove |
|---|---|---|
| Static OpenAPI lint (`tools/openapi_lint.py`, Spectral when installed) | Structural defects, missing error/operationId/idempotency, dangling `$ref` | Runtime behavior, auth, semantics |
| Schema/example validation | Examples conform to schemas | Server returns those shapes |
| Contract tests (request/response vs schema, mock server) | Producer and consumer agree on shape | Cross-service integration |
| Negative contract tests | Malformed input, foreign tenant, missing auth are rejected | Exhaustive rule coverage |
| Old-consumer fixture against new server | Real compatibility for one named client | Other/unknown clients |
| End-to-end | Wiring and integration | Every client variant |

Pick the narrowest level that carries the risk. Adding a field needs a schema check and an old-consumer fixture; changing an auth requirement needs a negative authorization test; changing pagination needs a page-walk test. Do not repeat the same assertion at every level.

## Static lint discipline

Run the local checker on every spec change:

```
$env:PYTHONDONTWRITEBYTECODE=1
py -3.13 tools/openapi_lint.py <spec.json>
py -3.13 tools/openapi_lint.py <spec.json> --json
```

The linter enforces: `operationId` presence and uniqueness, declared path parameters with `required: true`, a `4xx`/`default` response with schema, error responses referencing the shared error schema, declared idempotency header for mutating operations that opt in, `nullable` only with `type`, and resolvable component `$ref`. A clean run never substitutes for Rinne's review or for runtime tests. If a checker cannot run, report `TOOL_UNAVAILABLE`.

If the project already has Spectral (runtime.json lists it as an evidence tool), run the project's ruleset first; treat the bundled linter as the offline fallback for a JSON spec.

## Generating clients from the spec

- Treat the spec as the source; do not hand-edit generated clients (changes are lost on regeneration).
- Pin the generator version; regeneration is reproducible.
- Keep old and new generated clients in a compatibility check when the spec changes.
- Generated defaults for open enums, nullable fields and `additionalProperties` differ per generator; assert the client-facing types in a fixture, not just the wire contract.

## Old-consumer fixtures

Keep a small, named fixture per real consumer:

| Fixture | Contents |
|---|---|
| `consumer-x/v1/requests.json` | The requests the old client actually sends (including optional-field absence) |
| `consumer-x/v1/expectations.json` | The fields/statuses the old client reads, and its unknown-field tolerance |
| `consumer-x/v1/README.md` | The version, owner and last-known revision |

Run the old fixture against the new server. A failure is either a contract defect or a missing migration step; it is never "the client's fault" by default. Keep the fixture after migration for regression.

## Contract tests to write per change

1. Success example validates against the response schema.
2. Error example validates against the shared error schema.
3. Malformed body returns `400` with the documented field path.
4. Foreign tenant/object returns the documented authorization error.
5. Missing/invalid credentials return `401`.
6. An idempotent retry returns the original result.
7. Pagination page walk returns exact items without duplicates.
8. Each documented machine error `code` is triggered at least once.
9. Old-consumer fixture still works.

List which of these ran in this environment and which were skipped and why. Separate `Observed`/`Executed` from `Inference`.

## Migration of consumers

For a breaking change:

1. New shape exists alongside the old (or a new version), both contract-tested.
2. Old consumer fixtures still pass against the coexistence state.
3. Each known consumer has a migration owner and target date.
4. Removal date is recorded and announced; `Deprecation`/`Sunset` are served where applicable.
5. After removal, the old fixtures are retired only when the remaining consumer is proven gone or explicitly accepted.

Unknown consumers block removal. Record them as `OD-*` open decisions with owner Ritsuka.

## Handoff

Implementation: Kanade (and the owning service team). Data shape: Tamaki. Security and abuse review: Sae. Cross-system wiring and integration: Tsumugi. Independent verification of the contract evidence: Rinne. Owner acceptance of a material consumer-visible break: Ritsuka.