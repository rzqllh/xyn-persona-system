#!/usr/bin/env python3
"""harness.py - runnable checks for schema_review.py (Tamaki XYN).

Builds the clean fixture in an in-memory SQLite database and asserts the schema
loads with no FK violations, then runs the linter as a subprocess against both
fixtures and asserts exit codes and the planted rule IDs.

Standard library only. SQLite-only evidence; see README.md for the limits.

Usage:
    py -3.13 harness.py            # run every check, exit 0 only if all pass
"""

from __future__ import annotations

import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
TOOL = HERE / "schema_review.py"
CLEAN = HERE / "fixtures" / "clean_schema.sql"
DEFECTIVE = HERE / "fixtures" / "defective_schema.sql"

EXPECTED_DEFECTIVE = {
    "SR001", "SR003", "SR004", "SR005", "SR006", "SR007",
    "SR009", "SR011", "SR012", "SR013",
}


def run_tool(path: Path) -> tuple[int, dict]:
    proc = subprocess.run(
        [sys.executable, str(TOOL), str(path), "--json"],
        capture_output=True,
        text=True,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    payload = json.loads(proc.stdout) if proc.stdout.strip() else {}
    if proc.returncode not in (0, 1) and proc.stderr:
        raise AssertionError(f"tool failed on {path.name}: rc={proc.returncode} {proc.stderr.strip()}")
    return proc.returncode, payload


def check_clean_builds() -> str:
    sql = CLEAN.read_text(encoding="utf-8")
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute("PRAGMA foreign_keys=ON")
        assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1, "FK enforcement is OFF"
        conn.executescript(sql)
        violations = conn.execute("PRAGMA foreign_key_check").fetchall()
        assert not violations, f"clean schema has FK violations: {violations}"
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
        assert {"customers", "orders", "payments"} <= tables, f"missing tables: {tables}"
        # Customer 1 has an order with no payment (proves CASCADE in isolation).
        # Customer 2 has an order with a payment (proves RESTRICT blocks the delete).
        conn.execute(
            "INSERT INTO customers (email, full_name, account_status) VALUES ('a@b.c', 'A', 'active')"
        )
        conn.execute(
            "INSERT INTO customers (email, full_name, account_status) VALUES ('d@e.f', 'D', 'active')"
        )
        conn.execute(
            "INSERT INTO orders (customer_id, status, created_at, payment_status) "
            "VALUES (1, 'pending', 0, 'unpaid')"
        )
        conn.execute(
            "INSERT INTO orders (customer_id, status, created_at, payment_status) "
            "VALUES (2, 'paid', 0, 'captured')"
        )
        conn.execute(
            "INSERT INTO payments (order_id, method) VALUES (2, 'card')"
        )
        rejected = []
        for label, bad in (
            ("bad status", "INSERT INTO orders (customer_id, status, created_at, payment_status) "
                           "VALUES (1, 'nope', 0, 'unpaid')"),
            ("bad boolean", "INSERT INTO orders (customer_id, status, created_at, payment_status, is_paid) "
                            "VALUES (1, 'paid', 0, 'unpaid', 5)"),
            ("dangling FK", "INSERT INTO payments (order_id, method) VALUES (999, 'card')"),
        ):
            try:
                conn.execute(bad)
                rejected.append(f"{label}: NOT REJECTED")
            except sqlite3.IntegrityError:
                pass
        assert not rejected, "; ".join(rejected)
        # RESTRICT on payments.order_id blocks deleting a customer whose order has a payment.
        try:
            conn.execute("DELETE FROM customers WHERE id = 2")
            allowed = True
        except sqlite3.IntegrityError:
            allowed = False
        assert not allowed, "ON DELETE RESTRICT did not block deletion of a customer with payments"
        # CASCADE is the declared ON DELETE behaviour for orders.customer_id.
        conn.execute("DELETE FROM customers WHERE id = 1")
        left = conn.execute("SELECT count(*) FROM orders WHERE customer_id = 1").fetchone()[0]
        assert left == 0, f"ON DELETE CASCADE did not fire: {left} orders remain"
    finally:
        conn.close()
    return "clean DDL loads, CHECK/FK reject bad rows, CASCADE and RESTRICT fire"


def check_clean_lints() -> str:
    rc, payload = run_tool(CLEAN)
    summary = payload.get("summary", {})
    assert rc == 0, f"clean fixture exit {rc}, expected 0"
    assert summary == {"ERROR": 0, "WARN": 0, "INFO": 0}, f"clean fixture not silent: {summary}"
    return "clean fixture: exit 0, no findings"


def check_defective_rejected() -> str:
    rc, payload = run_tool(DEFECTIVE)
    assert rc == 1, f"defective fixture exit {rc}, expected 1"
    summary = payload.get("summary", {})
    assert summary.get("ERROR", 0) > 0, f"defective fixture produced no ERROR: {summary}"
    rules = {f["rule"] for f in payload.get("findings", [])}
    missing = EXPECTED_DEFECTIVE - rules
    assert not missing, f"defects not detected: {sorted(missing)}"
    counts = payload["summary"]
    return (
        f"defective fixture: exit 1, {counts['ERROR']} ERROR / {counts['WARN']} WARN / "
        f"{counts['INFO']} INFO; rules {','.join(sorted(rules))}"
    )


CHECKS = {
    "clean_builds": check_clean_builds,
    "clean_lints": check_clean_lints,
    "defective_rejected": check_defective_rejected,
}


def main(argv: list[str]) -> int:
    selected = argv[1:] or list(CHECKS)
    failed = 0
    for name in selected:
        if name not in CHECKS:
            print(f"FAIL {name}: unknown check")
            failed += 1
            continue
        try:
            detail = CHECKS[name]()
        except AssertionError as exc:
            print(f"FAIL {name}: {exc}")
            failed += 1
        except Exception as exc:  # noqa: BLE001 - report and keep going
            print(f"ERROR {name}: {type(exc).__name__}: {exc}")
            failed += 1
        else:
            print(f"PASS {name}: {detail}")
    print(f"--- {len(selected) - failed}/{len(selected)} checks passed (SQLite {sqlite3.sqlite_version})")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
