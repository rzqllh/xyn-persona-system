"""Run reservation, idempotency, outbox and job scenarios on the SQLite fixture.

Usage: python harness.py [scenario ...]     run scenarios (default: all)
       python harness.py check <db>        diff data/tables.json against a database
       python harness.py contract <db>     print live columns, unique indexes, FKs, DDL
Each scenario writes one JSON line. Exit 0 when all selected scenarios pass and
their post-state violates no invariant; exit 2 on failure or unknown scenario.
"""
from __future__ import annotations

import json
import pathlib
import sys
import tempfile
import threading

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fixture  # noqa: E402

PAYLOAD = {"item_id": 1}


def concurrent_reservation(db):
    fixture.seed_item(db, 1)
    barrier = threading.Barrier(2)
    results = {}
    errors = []

    def attempt(caller):
        barrier.wait()
        try:
            results[caller] = fixture.reserve(
                db, caller=caller, key="k-" + caller, item_id=1, payload=PAYLOAD
            )
        except Exception as exc:  # surfaced, not swallowed
            errors.append(type(exc).__name__ + ": " + str(exc))

    threads = [threading.Thread(target=attempt, args=(name,)) for name in ("alice", "bob")]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    statuses = sorted(results[caller]["status_code"] for caller in sorted(results))
    counts = fixture.table_counts(db)
    passed = statuses == [201, 409] and counts["reservations"] == 1 and not errors
    return {"statuses": statuses, "counts": counts, "errors": errors, "pass": passed}


def replay_and_reuse(db):
    fixture.seed_item(db, 1)
    first = fixture.reserve(db, caller="alice", key="k1", item_id=1, payload=PAYLOAD, sequence=1)
    replay = fixture.reserve(db, caller="alice", key="k1", item_id=1, payload=PAYLOAD, sequence=1)
    reuse = fixture.reserve(db, caller="alice", key="k1", item_id=1, payload={"item_id": 2}, sequence=3)
    counts = fixture.table_counts(db)
    passed = (
        first["status_code"] == 201
        and replay["replayed"] is True
        and replay["body"] == first["body"]
        and reuse["status_code"] == 409
        and reuse["replayed"] is False
        and counts["reservations"] == 1
    )
    return {"first": first, "replay": replay, "reuse": reuse, "counts": counts, "pass": passed}


def conflict_is_replayed(db):
    fixture.seed_item(db, 1)
    winner = fixture.reserve(db, caller="alice", key="k1", item_id=1, payload=PAYLOAD, sequence=1)
    loser = fixture.reserve(db, caller="bob", key="k1", item_id=1, payload=PAYLOAD, sequence=2)
    loser_replay = fixture.reserve(db, caller="bob", key="k1", item_id=1, payload=PAYLOAD, sequence=2)
    passed = (
        winner["status_code"] == 201
        and loser["status_code"] == 409
        and loser_replay["status_code"] == 409
        and loser_replay["replayed"] is True
    )
    return {"winner": winner["status_code"], "loser": loser["status_code"], "loser_replay": loser_replay, "pass": passed}


def outbox_duplicate_delivery(db):
    fixture.seed_item(db, 1)
    fixture.reserve(db, caller="alice", key="k1", item_id=1, payload=PAYLOAD, sequence=1)
    delivered = []
    sent = fixture.dispatch_outbox(db, delivered.append)
    first = fixture.consume(db, delivered[0])
    duplicate = fixture.consume(db, delivered[0])
    passed = sent == 1 and first["applied"] is True and duplicate["applied"] is False
    return {"dispatched": sent, "first": first["applied"], "duplicate": duplicate["applied"], "pass": passed}


def outbox_crash_before_mark(db):
    fixture.seed_item(db, 1)
    fixture.reserve(db, caller="alice", key="k1", item_id=1, payload=PAYLOAD, sequence=1)

    def crash(event):
        raise ConnectionError("simulated crash after delivery")

    try:
        fixture.dispatch_outbox(db, crash)
    except ConnectionError:
        crashed = True
    else:
        crashed = False
    delivered = []
    resent = fixture.dispatch_outbox(db, delivered.append)
    applied = [fixture.consume(db, event)["applied"] for event in delivered]
    passed = crashed and resent == 1 and applied == [True]
    return {"crashed": crashed, "resent": resent, "applied": applied, "pass": passed}


def bad_input_no_record(db):
    fixture.seed_item(db, 1)
    bad_item = fixture.reserve(db, caller="alice", key="k1", item_id=0, payload=PAYLOAD)
    missing = fixture.reserve(db, caller="alice", key="k2", item_id=99, payload={"item_id": 99})
    no_key = fixture.reserve(db, caller="alice", key="", item_id=1, payload=PAYLOAD)
    counts = fixture.table_counts(db)
    passed = (
        bad_item["status_code"] == 422
        and no_key["status_code"] == 422
        and missing["status_code"] == 409
        and counts["outbox"] == 0
    )
    return {
        "bad_item": bad_item["status_code"],
        "missing_item": missing["status_code"],
        "empty_key": no_key["status_code"],
        "counts": counts,
        "pass": passed,
    }


def job_claims_are_exclusive(db):
    ids = [fixture.add_job(db, {"n": number}) for number in range(6)]
    barrier = threading.Barrier(3)
    claims = []

    def worker(name):
        barrier.wait()
        claims.append(fixture.claim_job(db, worker=name))

    threads = [threading.Thread(target=worker, args=("w" + str(n),)) for n in range(3)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    claimed = sorted(claim["id"] for claim in claims if claim is not None)
    passed = claimed == ids[:3] and len(claimed) == len(set(claimed))
    return {"claimed": claimed, "pass": passed}


def job_retry_budget(db):
    job = fixture.add_job(db, {"n": 0})
    sequence = []
    for _ in range(3):
        claim = fixture.claim_job(db, worker="w1")
        sequence.append(claim is not None and fixture.finish_job(
            db, job, error="transient", max_attempts=3)["status"])
    reclaimer = fixture.claim_job(db, worker="w2")
    passed = sequence == ["pending", "pending", "failed"] and reclaimer is None
    return {"sequence": sequence, "reclaim_after_failed": reclaimer, "pass": passed}


CONTRACT = pathlib.Path(__file__).resolve().parent / "data" / "tables.json"


def contract():
    return json.loads(CONTRACT.read_text(encoding="utf-8"))


SCENARIOS = {
    "concurrent_reservation": concurrent_reservation,
    "replay_and_reuse": replay_and_reuse,
    "conflict_is_replayed": conflict_is_replayed,
    "outbox_duplicate_delivery": outbox_duplicate_delivery,
    "outbox_crash_before_mark": outbox_crash_before_mark,
    "bad_input_no_record": bad_input_no_record,
    "job_claims_are_exclusive": job_claims_are_exclusive,
    "job_retry_budget": job_retry_budget,
}


def inspect_schema(database):
    """Describe live objects: columns, unique indexes, checks and foreign keys."""
    found = {}
    connection = fixture.connect(database, read_only=True)
    try:
        tables = [row[0] for row in connection.execute(
            "select name from sqlite_master where type = 'table' and name not like 'sqlite_%' order by name"
        )]
        for table in tables:
            columns = {}
            for row in connection.execute("pragma table_info(" + table + ")"):
                columns[row["name"]] = row["type"].lower() or "any"
            unique = []
            for index in connection.execute("pragma index_list(" + table + ")").fetchall():
                if index["unique"] and index["origin"] == "u":
                    cols = [col["name"] for col in connection.execute(
                        "pragma index_info(" + index["name"] + ")")]
                    unique.append(cols)
            sql = connection.execute(
                "select sql from sqlite_master where type = 'table' and name = ?", (table,)
            ).fetchone()[0]
            foreign = [
                {"column": row[3], "references": row[2] + "." + row[4]}
                for row in connection.execute("pragma foreign_key_list(" + table + ")")
            ]
            found[table] = {
                "columns": columns,
                "unique": sorted(unique),
                "foreign_keys": foreign,
                "sql": sql,
            }
    finally:
        connection.close()
    return found


def compare_contract(contract, database):
    """Diff a declared contract (data/tables.json) against the live database."""
    live = inspect_schema(database)
    findings = []
    for table in contract["tables"]:
        name = table["name"]
        if name not in live:
            findings.append({"table": name, "problem": "missing table"})
            continue
        actual = live[name]
        for column, expected_type in table["columns"].items():
            if column not in actual["columns"]:
                findings.append({"table": name, "problem": "missing column " + column})
            elif actual["columns"][column] != expected_type.lower():
                findings.append({"table": name, "problem": "type drift " + column,
                                 "expected": expected_type.lower(), "actual": actual["columns"][column]})
        for cols in table.get("unique", []):
            if sorted(cols) not in actual["unique"]:
                findings.append({"table": name, "problem": "missing unique " + ",".join(cols)})
        for check in table.get("checks", []):
            if check.lower() not in actual["sql"].lower():
                findings.append({"table": name, "problem": "missing check " + check})
        for fk in table.get("foreign_keys", []):
            if fk not in actual["foreign_keys"]:
                findings.append({"table": name, "problem": "missing foreign key " + fk["column"]})
    return findings


def _database_arg(argv):
    if not argv:
        print("provide a database path", file=sys.stderr)
        return None
    return pathlib.Path(argv[0])


def main(argv):
    if argv[:1] == ["check"]:
        database = _database_arg(argv[1:])
        if database is None:
            return 2
        findings = compare_contract(contract(), database)
        print(json.dumps({"database": str(database), "findings": findings, "pass": not findings}, sort_keys=True))
        return 0 if not findings else 1
    if argv[:1] == ["contract"]:
        database = _database_arg(argv[1:])
        if database is None or not database.exists():
            print("database not found", file=sys.stderr)
            return 2
        print(json.dumps(inspect_schema(database), indent=2, sort_keys=True, default=str))
        return 0
    names = argv
    selected = names or list(SCENARIOS)
    unknown = [name for name in selected if name not in SCENARIOS]
    if unknown:
        print("unknown scenario(s): " + ", ".join(unknown), file=sys.stderr)
        return 2
    failures = 0
    # Windows may refuse to unlink a freshly closed WAL file; cleanup is best effort.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temporary:
        for name in selected:
            db = pathlib.Path(temporary) / (name + ".sqlite3")
            fixture.setup(db)
            try:
                report = SCENARIOS[name](db)
            except Exception as exc:
                report = {"error": type(exc).__name__ + ": " + str(exc), "pass": False}
            violations = fixture.check_invariants(db)
            report["scenario"] = name
            report["invariant_violations"] = violations
            report["pass"] = report["pass"] and not violations
            failures += 0 if report["pass"] else 1
            print(json.dumps(report, sort_keys=True))
    return 0 if failures == 0 else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))