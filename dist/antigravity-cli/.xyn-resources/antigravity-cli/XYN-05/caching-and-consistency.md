# Caching and consistency

Source rules: [transactions and consistency](../upstream/skills/superior-database/references/transactions-and-consistency.md) (caches and replicas), [superior logic](../upstream/skills/superior-logic/SKILL.md) (one authoritative owner), [graceful degradation](../upstream/skills/superior-reliability/references/resilience-and-graceful-degradation.md) (fallbacks).

## Establish a consistency contract first

For each cached read state: key ownership, namespace, TTL, invalidation trigger, the stale-read tolerance in product terms, and what the caller sees when cache and source disagree. A cache clearance mitigates a stale window; it does not repair a broken invalidation contract. Do not add a cache before measurement shows pressure; premature caches become a second source of truth with harder bugs.

| Read class | Pattern |
|---|---|
| Cheap, always current | No cache |
| Tolerates bounded staleness | TTL chosen from the tolerance, cache-aside |
| Requires read-your-writes after the caller's own write | Bypass cache for that caller or version the key on write |
| Expensive and authoritative (money, permissions, inventory) | Cache only a permission-checked, tenant-scoped projection, never the raw authorization decision |

## Cache identity

- Include every factor the result depends on: tenant, caller's authorized scope, locale, feature flags, pagination cursor.
- Version the value when its shape changes on deploy; otherwise old readers deserialize new values wrongly.
- Empty reads, negative lookups and errors are distinct states; do not cache "not found" forever after a later create.

## Invalidation

| Trigger | Mechanism |
|---|---|
| Single-row update | Delete the specific key after the write commits |
| Bulk update | Delete by namespace prefix or version the namespace |
| Policy or deploy change | Bump the namespace version |
| Source-of-truth repair | Invalidate after the repair, never as the repair |

Delete after commit, not before. A delete inside a transaction that rolls back leaves the cache empty while the source is unchanged, and a concurrent read repopulates stale data — a revalidation race; a delete-after-commit plus a short TTL caps the window.

## Failure behavior

- Authoritative writes must not depend on cache availability. A cache-down path is a slower source read, not a failed write.
- Simultaneous misses on a hot key: accept one fetch (single-flight) or accept thundering herd deliberately; state which.
- Serve-stale fallback must never present stale permissions, prices or balances as current.

## Traps

| Trap | Consequence |
|---|---|
| Cache key omits tenant | Cross-tenant leak |
| Cache payload excludes authorization context | Wrong user sees data |
| Write-through without a durable source update | Durable data lost on cache eviction |
| TTL "forever" on mutable data | Permanent staleness |
| Caching negative result on auth error | Lockout after the user is authorized |

Hand-off: distributed cache infrastructure to Ritsuko; authorization-scoping review to Sae.