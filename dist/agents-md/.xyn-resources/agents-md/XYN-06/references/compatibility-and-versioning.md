# Compatibility and versioning

Use when a field, enum, default, validation rule, status code, route or auth requirement changes, or when deciding whether a version boundary is needed.

## Classify the change first

Compatibility is judged from both directions and from every consumer, not from the diff size.

| Class | Old request still accepted and parsed | Old client still reads new response | Needs version boundary or deprecation window |
|---|---|---|---|
| `non-breaking` (additive) | Yes | Yes, if client tolerates unknown fields | No |
| `semantic` (behavioral) | Yes | Yes, but result meaning or timing changes | No, but document and test it |
| `breaking` (wire) | No, or old client misreads | No | Yes |

`semantic` changes are the ones that leak in as "minor". They include: a default value changing, an error moving from `200` to `409`, ordering becoming unstable, a field becoming `null` where it was always present, a timestamp changing precision or zone, an id changing format, a permission requirement widening, and a filter returning a different set.

## Change matrix

| Change | Class | Condition that keeps it non-breaking |
|---|---|---|
| Add optional request field | non-breaking | Server has a safe default and ignores absence |
| Add required request field | **breaking** | Old callers now get `400` |
| Remove or rename request field | **breaking** | Never silently; accept both during a transition |
| Add response field | non-breaking | Clients ignore unknown fields; strict clients need the transition |
| Remove or rename response field | **breaking** | Only after every known consumer migrates |
| Add enum value | semantic → breaking for strict clients | Only if clients handle unknown values (see below) |
| Remove enum value | **breaking** | Existing stored values may still be emitted |
| Widen enum (accept more) | non-breaking | Output enum unchanged |
| Make required field optional | non-breaking for clients | Producers must still send it until deprecation completes |
| Make optional field required on output | **breaking** | Old parsers may assume absence |
| Tighten validation (length, format, range) | **breaking** | Existing valid requests can start failing |
| Loosen validation | non-breaking | Stored data still must satisfy the shape |
| Change field type (`string`→`integer`) | **breaking** | Never in place; add a new field |
| Change status code for a case | semantic → breaking | New code must be documented and clients updated |
| New route | non-breaking | Separate contract for the new route |
| Change auth requirement on existing route | **breaking** | Old callers lose access |
| Change rate-limit policy | semantic | Within documented limits |

## Enum and unknown-value handling

Open enums break strict clients. Decide explicitly:

- **Closed enum**: unknown value is a contract violation; adding a value is breaking.
- **Open enum**: clients must keep an `unknown` fallback and must not crash or re-serialize an unrecognized value as something else. State it in the description. Generator support matters: many codegen outputs make closed enums by default.
- Tagged unions: define behavior for the unknown tag, not only the known variants.

```yaml
status:
  type: string
  enum: [pending, paid, refunded]
  x-enum-open: true
  description: |
    Unknown values are possible for forward compatibility; clients must
    keep unknown values verbatim and present a generic state.
```

## Null versus absent

These are different contracts:

| Shape | Wire meaning | Use for |
|---|---|---|
| Field absent | Not provided / not applicable | Partial updates (`PATCH`), optional filters |
| Field present, `null` | Explicitly cleared | "Set to nothing" semantics |
| Field present, value | Set | |
| Field always present, non-null | Guaranteed | Response invariants |

Rules: `PATCH` uses absent = unchanged and `null` = clear only if the description says so. If `null` is not allowed, validation rejects it; it is not "treated as absent". Do not flip a field from optional to always-present or back without classifying the change.

## Versioning boundaries

Choose one of:

| Strategy | When | Risk |
|---|---|---|
| Additive evolution only | Compatible changes | Leaks into infinite versions if not disciplined |
| URI version `/v2` | Large, independently maintained behavior break | Duplicates routes and docs; needs support window |
| Header / media type (`Accept: application/vnd.x.v2+json`) | Same URL, different representation | Harder to route, harder to cache, harder to test |
| Date-based version (Stripe style) | Many small semantic changes | Requires per-version transformation logic |

Whichever is chosen, every version declares: `introduced`, `deprecated-at`, `sunset-at` (or removal condition), the routing rule, and who owns client migration. A version is not permanent by accident. `Deprecation` and `Sunset` response headers, plus a `Link: rel="successor-version"`, are the minimum signal when the project serves multiple versions.

## Deprecation sequence

1. Announce: mark the operation/field `deprecated: true` with a description naming the replacement and the removal condition.
2. Instrument: pass-through usage counters per version, operation and known consumer where policy allows.
3. Coexist: old and new shapes work simultaneously; both are contract-tested.
4. Migrate: publish a guide and an old-consumer fixture; track remaining consumers by name, not "the client team".
5. Remove: only after the usage window closes, with a dated removal, and after Rinne verifies the new contract.

If a consumer is `Unknown`, removal is blocked until it is named. That is an `OD-*` handoff to Ritsuka, not a guess.

## Field ownership and migration of stored values

Wire compatibility is not data compatibility. When a stored column changes shape, the API can still emit the old shape only if the data is readable both ways (or a translation layer exists). Coordinate the API-visible change with Tamaki's expand/migrate/contract sequence. The API contract must not promise a shape the database cannot serve during the transition window.

## Decision records

Record a short ADR only when the decision is hard to reverse and surprising: which versioning strategy, which enum becomes closed, which field becomes required, which version is being sunset. Use `upstream/skills/domain-modeling/ADR-FORMAT.md`. Routine additive changes do not need one.