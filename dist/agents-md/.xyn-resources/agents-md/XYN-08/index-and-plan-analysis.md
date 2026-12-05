# Index and plan analysis

Source rules: [superior database index method](../upstream/skills/superior-database/references/schema-query-and-index-design.md) and the Supabase Postgres `query-*`, `data-*`, `schema-foreign-key-indexes`, `monitor-explain-analyze` files under [upstream Postgres references](../upstream/skills/supabase-postgres-best-practices/references/). Each rule file has the wrong/right SQL pair — open it before writing the index.

## Decide from the query, not the column

For each candidate index, write down:

- the predicate columns and their expected selectivity (equality vs range vs `LIKE` prefix);
- join keys and the join order the planner is likely to choose;
- the `ORDER BY` and its deterministic tie-break;
- the projected columns (for covering decisions);
- write frequency of the table (every index taxes every insert/update);
- the plan you actually saw, and on what data.

A column that "looks like it should be indexed" is not an access path. The harness and linter are static; they cannot prove an index is used.

## Composite index order

- **Equality columns first, then range/order columns.** `(status, created_at DESC)` serves `WHERE status = ? ORDER BY created_at DESC`; `(created_at, status)` does not filter status efficiently.
- The **leftmost prefix rule**: `(a, b, c)` serves `WHERE a = ?`, `WHERE a = ? AND b = ?`, and `WHERE a = ? AND b = ? AND c > ?`, but not `WHERE b = ?` alone.
- **Low-cardinality leading columns are usually wasted.** A boolean or a 3-value status as the first column produces a poor selectivity walk; either use a *partial* index for the dominant value or move selective columns first. **SQLite-verified SR012** flags a composite index whose leading column also appears in a `CHECK` (a sign of low cardinality). **SR013** (info) flags an index that is just a leading prefix of a longer index (the longer one already serves those scans).

## Index families (Postgres)

| Index | Use |
|---|---|
| B-tree (default) | Equality and range on ordered types |
| Partial (`WHERE ...`) | Stable filter (soft-deleted rows, pending work); smaller and faster |
| Covering (`INCLUDE (...)`) | Index-only scans for a hot projection |
| GIN | `jsonb`, arrays, full-text |
| BRIN | Huge append-only/time-correlated tables |
| Hash | Equality-only, rarely worth it over B-tree |

Each has wrong/right examples in `query-index-types.md`, `query-partial-indexes.md`, `query-covering-indexes.md`.

## Primary (candidate) keys and foreign keys

- Index every **FK child column** — Postgres does not, and SQLite FK enforcement scans on delete/update of the parent. **SQLite-verified SR004** flags an FK column with no index whose leading position is that column.
- Declare `ON DELETE`; see [schema-integrity](schema-integrity.md).
- A composite FK (`(tenant_id, user_id)`) is served only by an index with the same leading order; a single `user_id` index does not cover it.

## Reading plans

Postgres:

```sql
explain (analyze, buffers, format text)
select o.id from orders o
where o.customer_id = $1 and o.status = 'pending'
order by o.created_at desc limit 50;
```

What to read, in order: node type and **rows estimate vs actual** (`rows=50` estimated vs `actual rows=50000` is a statistics/selectivity problem, often fixed by `ANALYZE`), `Rows Removed by Filter` (missing or wrong index), `Buffers: read >> hit` (cache pressure), `Sort Method: external merge` (`work_mem`), and a `Nested Loop` with high `loops` (N+1 at the plan level).

SQLite:

```sql
explain query plan
select id from orders where customer_id = 1 and status = 'pending';
```

`SEARCH orders USING INDEX ix_orders_customer_created` is an index seek; `SCAN orders` is a full table scan. SQLite does not show per-node timing; `EXPLAIN` is shape evidence, not cost evidence.

## N+1 and pagination

- **N+1**: a parent query plus one query per child row. Detect it at the call site that issues the loop; fix with a join, `IN (...)` batch, or a dataloader — not by adding an index. Plan form: a `Nested Loop` whose inner node runs once per outer row.
- **Offset pagination** costs `O(offset)` and drifts under concurrent inserts/deletes. Prefer keyset on `(sort_col, id)`:

```sql
select id, created_at from orders
where (customer_id, created_at, id) < ($cust, $last_created, $last_id)
order by created_at desc, id desc limit 50;
```

State the drift/cost explicitly if the product needs page numbers. Rule: `data-pagination.md`.

## Index maintenance cost

Each index adds write amplification (every insert/update touches the index), storage and cache pressure. Remove an index only after proving no query, constraint or operational job depends on it (`safe-migrations-and-backfills.md`). Duplicate indexes (**SR009**) and prefix-redundant indexes (**SR013**) are pure cost.

Hand-off: query shapes that the service issues are Kanade's; if the fix is really "stop issuing N queries", route it to Kanade and keep the index decision here. Latency goals and load-test evidence go with Suzune (`21_xyn_perf`).
