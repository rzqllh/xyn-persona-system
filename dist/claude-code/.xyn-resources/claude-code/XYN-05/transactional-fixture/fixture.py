"""Runnable backend fixture: reservation, idempotent replay, outbox and jobs.

Standard library only (Python 3.10+). Uses the bundled sqlite3 module so the
transaction, constraint and concurrency behavior is executable on any host.
Callers that pass ``connection`` use their own connection (one request per
connection); otherwise the function opens a short-lived write connection.
"""
from __future__ import annotations

import json
import pathlib
import sqlite3
import time
import uuid

CONFLICT = 409
CREATED = 201
BAD_REQUEST = 422

SCHEMA = """
create table items (
    id integer primary key,
    reserved integer not null default 0 check (reserved in (0, 1)),
    reserved_by text
);
create table reservations (
    id text primary key,
    item_id integer not null references items(id),
    caller text not null,
    unique (item_id)
);
create table idempotency_records (
    caller text not null,
    operation text not null,
    key text not null,
    fingerprint text not null,
    status_code integer not null,
    response text not null,
    primary key (caller, operation, key)
);
create table outbox (
    id integer primary key autoincrement,
    event_id text not null unique,
    topic text not null,
    payload text not null,
    published integer not null default 0 check (published in (0, 1))
);
create table consumer_effects (
    event_id text primary key,
    effect text not null
);
create table jobs (
    id integer primary key autoincrement,
    status text not null default 'pending'
        check (status in ('pending', 'processing', 'done', 'failed')),
    payload text not null,
    attempts integer not null default 0 check (attempts >= 0),
    worker text,
    last_error text
);
pragma user_version = 1;
"""


def connect(path, *, timeout=5.0, read_only=False):
    url = "file:" + pathlib.Path(path).resolve().as_posix()
    if read_only:
        connection = sqlite3.connect(url + "?mode=ro", uri=True, timeout=timeout)
    else:
        connection = sqlite3.connect(url, uri=True, timeout=timeout)
    connection.row_factory = sqlite3.Row
    connection.execute("pragma foreign_keys = on")
    connection.execute("pragma busy_timeout = 5000")
    return connection


def setup(path):
    """Create a fresh fixture database with the intended constraints."""
    path = pathlib.Path(path)
    if path.exists():
        path.unlink()
    connection = connect(path)
    try:
        connection.execute("pragma journal_mode = wal")
        connection.executescript(SCHEMA)
        connection.commit()
    finally:
        connection.close()
    return path


def seed_item(path, item_id=1):
    with connect(path) as connection:
        connection.execute("insert into items (id) values (?)", (item_id,))


def fingerprint(payload):
    return json.dumps(payload, sort_keys=True, separators=(",", ":"))


def reserve(path, *, caller, key, item_id, payload, sequence=None, connection=None):
    """Reserve one item idempotently.

    Invariant: item.reserved is 1 and exactly one reservation row exists for it.
    A replay with the same caller/key/payload returns the stored outcome.
    Reusing a key with a different payload is rejected without side effects.
    Partial failures leave no reservation, idempotency record or outbox row.
    """
    if not isinstance(caller, str) or not caller or not isinstance(key, str) or not key:
        return {"status_code": BAD_REQUEST, "error": "caller and idempotency key are required"}
    if not isinstance(item_id, int) or isinstance(item_id, bool) or item_id <= 0:
        return {"status_code": BAD_REQUEST, "error": "item_id must be a positive integer"}
    if not isinstance(payload, dict):
        return {"status_code": BAD_REQUEST, "error": "payload must be an object"}
    payload_fingerprint = fingerprint(payload)
    owned = connection is None
    connection = connection or connect(path)
    try:
        connection.execute("begin immediate")
        stored = connection.execute(
            "select fingerprint, status_code, response from idempotency_records "
            "where caller = ? and operation = 'reserve' and key = ?",
            (caller, key),
        ).fetchone()
        if stored is not None:
            if stored["fingerprint"] != payload_fingerprint:
                result = {
                    "status_code": CONFLICT,
                    "error": "idempotency key reused with a different payload",
                    "replayed": False,
                }
            else:
                result = {
                    "status_code": stored["status_code"],
                    "body": json.loads(stored["response"]),
                    "replayed": True,
                }
        else:
            available = connection.execute(
                "update items set reserved = 1, reserved_by = ? where id = ? and reserved = 0",
                (caller, item_id),
            )
            if available.rowcount != 1:
                body = {"error": "item unavailable"}
            else:
                reservation_id = "res_" + (str(sequence) if sequence is not None else uuid.uuid4().hex[:16])
                connection.execute(
                    "insert into reservations (id, item_id, caller) values (?, ?, ?)",
                    (reservation_id, item_id, caller),
                )
                body = {"reservation_id": reservation_id, "item_id": item_id}
                connection.execute(
                    "insert into outbox (event_id, topic, payload) "
                    "values (?, 'reservation.created', ?)",
                    ("evt_" + reservation_id, json.dumps(body, sort_keys=True)),
                )
            status_code = CREATED if "reservation_id" in body else CONFLICT
            connection.execute(
                "insert into idempotency_records "
                "(caller, operation, key, fingerprint, status_code, response) "
                "values (?, 'reserve', ?, ?, ?, ?)",
                (caller, key, payload_fingerprint, status_code, json.dumps(body, sort_keys=True)),
            )
            result = {"status_code": status_code, "body": body, "replayed": False}
        connection.commit()
        return result
    except BaseException:
        connection.rollback()
        raise
    finally:
        if owned:
            connection.close()


def dispatch_outbox(path, deliver, *, batch=10, pause=0.0):
    """Publish unpublished outbox rows at least once; mark after delivery.

    A crash before the marker commit causes redelivery, which the consumer dedups.
    """
    delivered = 0
    for _ in range(batch):
        connection = connect(path)
        try:
            connection.execute("begin immediate")
            row = connection.execute(
                "select id, event_id, topic, payload from outbox "
                "where published = 0 order by id limit 1"
            ).fetchone()
            if row is None:
                connection.execute("rollback")
                break
            event = {
                "event_id": row["event_id"],
                "topic": row["topic"],
                "payload": json.loads(row["payload"]),
            }
            if pause:
                time.sleep(pause)
            deliver(event)
            connection.execute("update outbox set published = 1 where id = ?", (row["id"],))
            connection.commit()
            delivered += 1
        except BaseException:
            connection.rollback()
            raise
        finally:
            connection.close()
    return delivered


def consume(path, event):
    """Apply an event exactly once; the dedup decision is inside the transaction."""
    connection = connect(path)
    try:
        connection.execute("begin immediate")
        inserted = connection.execute(
            "insert into consumer_effects (event_id, effect) values (?, ?) "
            "on conflict (event_id) do nothing",
            (event["event_id"], event["topic"]),
        )
        connection.commit()
        return {"event_id": event["event_id"], "applied": inserted.rowcount == 1}
    except BaseException:
        connection.rollback()
        raise
    finally:
        connection.close()


def claim_job(path, *, worker):
    """Claim the oldest pending job atomically; concurrent workers get distinct rows."""
    connection = connect(path)
    try:
        connection.execute("begin immediate")
        row = connection.execute(
            "update jobs set status = 'processing', worker = ? "
            "where id = (select id from jobs where status = 'pending' order by id limit 1) "
            "returning id, payload",
            (worker,),
        ).fetchone()
        connection.commit()
        if row is None:
            return None
        return {"id": row["id"], "payload": json.loads(row["payload"])}
    except BaseException:
        connection.rollback()
        raise
    finally:
        connection.close()


def finish_job(path, job_id, *, error=None, max_attempts=3):
    """Record one attempt. Exhausted retries become terminal 'failed' and unclaimable."""
    connection = connect(path)
    try:
        connection.execute("begin immediate")
        row = connection.execute(
            "select attempts from jobs where id = ? and status = 'processing'", (job_id,)
        ).fetchone()
        if row is None:
            raise KeyError("job " + str(job_id) + " is not claimed")
        attempts = row["attempts"] + 1
        if error is None:
            status = "done"
        elif attempts >= max_attempts:
            status = "failed"
        else:
            status = "pending"
        connection.execute(
            "update jobs set status = ?, attempts = ?, last_error = ?, worker = null where id = ?",
            (status, attempts, error, job_id),
        )
        connection.commit()
        return {"id": job_id, "status": status, "attempts": attempts}
    except BaseException:
        connection.rollback()
        raise
    finally:
        connection.close()


def add_job(path, payload):
    with connect(path) as connection:
        cursor = connection.execute(
            "insert into jobs (payload) values (?)", (json.dumps(payload, sort_keys=True),)
        )
        return int(cursor.lastrowid)


def table_counts(path):
    out = {}
    connection = connect(path, read_only=True)
    try:
        for (name,) in connection.execute(
            "select name from sqlite_master where type = 'table' "
            "and name not like 'sqlite_%' order by name"
        ).fetchall():
            out[name] = connection.execute("select count(*) from " + name).fetchone()[0]
    finally:
        connection.close()
    return out


def check_invariants(path, *, max_attempts=3):
    """Return violated invariant labels. Empty list means every invariant holds."""
    checks = {
        "one-reservation-per-item": (
            "select count(*) from (select item_id from reservations "
            "group by item_id having count(*) > 1)"
        ),
        "reserved-matches-reservation": (
            "select count(*) from items i where (i.reserved = 1) <> "
            "(exists (select 1 from reservations r where r.item_id = i.id))"
        ),
        "reservation-implies-outbox-event": (
            "select count(*) from reservations r where not exists "
            "(select 1 from outbox o where o.event_id = 'evt_' || r.id)"
        ),
        "consumer-effect-has-source-event": (
            "select count(*) from consumer_effects c where not exists "
            "(select 1 from outbox o where o.event_id = c.event_id)"
        ),
        "attempts-within-budget": (
            "select count(*) from jobs where attempts > " + str(int(max_attempts))
        ),
        "finished-jobs-unclaimed": (
            "select count(*) from jobs where status in ('done', 'failed') "
            "and worker is not null"
        ),
    }
    violations = []
    connection = connect(path, read_only=True)
    try:
        for label, sql in checks.items():
            if connection.execute(sql).fetchone()[0]:
                violations.append(label)
    finally:
        connection.close()
    return violations