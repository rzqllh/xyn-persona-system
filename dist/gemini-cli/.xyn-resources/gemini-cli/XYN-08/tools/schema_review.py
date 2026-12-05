#!/usr/bin/env python3
"""schema_review.py - static DDL linter for SQLite-backed schema files (Tamaki XYN).

Reads one or more SQL DDL files (CREATE TABLE / CREATE INDEX), loads them into a
throw-away in-memory SQLite database so the engine validates syntax, then runs the
rule set below and prints findings with severity and rule IDs.

SQLite-only evidence. It does not interpret Postgres-only statements (jsonb,
timestamptz, CREATE TYPE, ALTER TABLE, triggers, partial-expression indexes).
Parity caveats live in README.md.

Exit codes:
    0  every file loaded and no ERROR findings
    1  at least one ERROR finding (WARN/INFO alone do not fail)
    2  a file could not be read, split, or loaded by SQLite

Usage:
    py -3.13 schema_review.py FILE [FILE ...] [--json] [--threshold WARN|ERROR]
"""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from dataclasses import dataclass, field


SEVERITY_RANK = {"INFO": 1, "WARN": 2, "ERROR": 3}

# A bare "<x>_status" is enum-like unless <x> is one of these generic words
# (e.g. "order_status" is enum-like; "row_status" is treated as a plain flag).
NON_ENUM_WORDS = frozenset({"value", "values", "row", "rowset"})
TIMESTAMP_TOKENS = ("date", "time", "at", "ts")
BOOLEAN_TOKENS = ("is", "has", "active", "enabled", "flag", "deleted", "visible")

INT_TYPE_RE = re.compile(r"^(tiny|small|medium|big|unsigned\s+big)?int(eger)?\s*(\(\s*\d+\s*\))?$")
NON_INT_PK_RE = re.compile(r"\b(real|float|double|numeric|decimal|blob|json|jsonb)\b")

LINE_COMMENT_RE = re.compile(r"--[^\n]*")
BLOCK_COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)
STRING_RE = re.compile(r"'(?:''|[^'])*'")
IDENT_RE = re.compile(r'^\s*("(?:[^"]|"")*"|`[^`]*`|\[[^\]]*\]|[A-Za-z_][A-Za-z0-9_]*)')


@dataclass
class Index:
    name: str
    table: str
    columns: list[str]
    unique: bool = False
    where: str | None = None


@dataclass
class Table:
    name: str
    columns: list[str] = field(default_factory=list)
    not_null: set[str] = field(default_factory=set)
    col_types: dict[str, str] = field(default_factory=dict)
    pk_inline: list[str] = field(default_factory=list)
    pk_table: list[str] = field(default_factory=list)
    unique_columns: list[tuple[str, bool]] = field(default_factory=list)
    unique_tables: list[list[str]] = field(default_factory=list)
    foreign_keys: list[tuple[str, bool]] = field(default_factory=list)
    checks: list[tuple[str, str]] = field(default_factory=list)

    @property
    def primary_key(self) -> list[str]:
        return self.pk_inline or self.pk_table


@dataclass
class Finding:
    rule: str
    severity: str
    message: str
    file: str
    table: str | None = None
    column: str | None = None
    line: int | None = None

    def as_dict(self) -> dict:
        return {
            "rule": self.rule,
            "severity": self.severity,
            "file": self.file,
            "line": self.line,
            "table": self.table,
            "column": self.column,
            "message": self.message,
        }


class InputError(Exception):
    """Raised when a file cannot be split safely."""


def strip_for_scan(sql: str) -> str:
    """Blank comments and string literals while preserving length and newlines."""

    def blank(match: re.Match[str]) -> str:
        return "".join("\n" if ch == "\n" else " " for ch in match.group(0))

    sql = BLOCK_COMMENT_RE.sub(blank, sql)
    sql = LINE_COMMENT_RE.sub(blank, sql)
    return STRING_RE.sub(blank, sql)


def split_statements(sql: str) -> list[tuple[str, int]]:
    out: list[tuple[str, int]] = []
    scan = strip_for_scan(sql)
    start = 0
    line = 1
    stmt_line = 1
    for i, ch in enumerate(scan):
        if ch == ";":
            emit(sql[start:i], stmt_line, out)
            start = i + 1
            stmt_line = line
        if ch == "\n":
            line += 1
    emit(sql[start:], stmt_line, out)
    return out


def emit(raw: str, start_line: int, out: list[tuple[str, int]]) -> None:
    """Drop leading comment/whitespace but keep the real statement line number."""
    trimmed = raw.lstrip()
    while trimmed.startswith("--"):
        nl = trimmed.find("\n")
        if nl == -1:
            return
        trimmed = trimmed[nl + 1 :].lstrip()
    while trimmed.startswith("/*"):
        end = trimmed.find("*/")
        if end == -1:
            return
        trimmed = trimmed[end + 2 :].lstrip()
    if trimmed:
        offset_line = start_line + raw.count("\n") - trimmed.count("\n")
        out.append((trimmed, offset_line))


def strip_leading_comments(text: str) -> str:
    text = text.lstrip()
    while True:
        if text.startswith("--"):
            nl = text.find("\n")
            if nl == -1:
                return ""
            text = text[nl + 1 :].lstrip()
            continue
        if text.startswith("/*"):
            end = text.find("*/")
            if end == -1:
                return ""
            text = text[end + 2 :].lstrip()
            continue
        return text


def find_matching_paren(text: str) -> int:
    depth = 0
    scan = strip_for_scan(text)
    for i, ch in enumerate(scan):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return i
    raise InputError("unbalanced parentheses")


def split_top_level(text: str, sep: str = ",") -> list[str]:
    parts: list[str] = []
    depth = 0
    start = 0
    scan = strip_for_scan(text)
    for i, ch in enumerate(scan):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == sep and depth == 0:
            parts.append(text[start:i].strip())
            start = i + 1
    parts.append(text[start:].strip())
    return [p for p in parts if p]


def ident_value(raw: str) -> str:
    raw = raw.strip()
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "\"`[":
        inner = raw[1:-1]
        return inner.replace('""', '"') if raw[0] == '"' else inner
    return raw


def parse_column_list(text: str) -> list[str] | None:
    text = text.strip()
    if not text.startswith("("):
        return None
    end = find_matching_paren(text)
    cols: list[str] = []
    for part in split_top_level(text[1:end]):
        part = part.strip()
        m = IDENT_RE.match(part)
        if m is None:
            return None
        rest = part[m.end() :].strip()
        if rest and not re.match(r"^(asc|desc|collate\b|autoinc\b)", rest, re.IGNORECASE):
            return None
        cols.append(ident_value(m.group(1)))
    return cols if cols else None


def parse_table_item(item: str, table: Table) -> None:
    item = strip_leading_comments(item)
    if not item:
        return
    m = IDENT_RE.match(item)
    if m is None:
        return
    head = strip_for_scan(item)
    first_word = ident_value(m.group(1)).upper()
    if first_word == "CONSTRAINT":
        rest = item[m.end() :].strip()
        name = IDENT_RE.match(rest)
        if name is None:
            return
        item = rest[name.end() :].strip()
        m = IDENT_RE.match(item)
        if m is None:
            return
        head = strip_for_scan(item)
        first_word = ident_value(m.group(1)).upper()
    tail = item[m.end() :].strip()
    if first_word == "PRIMARY":
        cols = parse_column_list(tail)
        if cols:
            table.pk_table = cols
            table.not_null.update(cols)
        return
    if first_word == "UNIQUE":
        cols = parse_column_list(tail)
        if cols:
            table.unique_tables.append(cols)
        return
    if first_word == "FOREIGN":
        fk = re.match(r"FOREIGN\s+KEY\s*\((.*?)\)", item, re.IGNORECASE | re.DOTALL)
        if fk:
            cols = parse_column_list("(" + fk.group(1) + ")") or []
            has_on_delete = bool(re.search(r"\bON\s+DELETE\b", head, re.IGNORECASE))
            for col in cols:
                table.foreign_keys.append((col, has_on_delete))
        return
    if first_word == "CHECK":
        if tail.startswith("("):
            end = find_matching_paren(tail)
            table.checks.append((tail[1:end], ""))
        return
    if first_word == "EXCLUDE":
        return

    col = ident_value(m.group(1))
    tokens: list[str] = []
    leftover = tail
    type_stop = {
        "PRIMARY", "NOT", "NULL", "UNIQUE", "CHECK", "REFERENCES", "DEFAULT", "COLLATE",
        "GENERATED", "AS", "AUTOINCREMENT", "CONSTRAINT",
    }
    while True:
        tm = re.match(r"^\s*([A-Za-z_][A-Za-z0-9_]*)", leftover)
        if tm is None or tm.group(1).upper() in type_stop:
            break
        tokens.append(tm.group(1).lower())
        leftover = leftover[tm.end() :]
    paren = re.match(r"^\s*\((\d+)\)", leftover)
    if tokens and tokens[0] in ("varchar", "char", "nvarchar"):
        tokens = [tokens[0] + (f"({paren.group(1)})" if paren else "()")]
    elif paren and tokens:
        tokens.append(paren.group(1))
    table.columns.append(col)
    table.col_types[col] = " ".join(tokens)

    attr_start = m.end()
    process_column_attrs(item[attr_start:], col, table)


def process_column_attrs(attr_text: str, col: str, table: Table) -> None:
    attr = strip_for_scan(attr_text)
    if re.search(r"\bNOT\s+NULL\b", attr, re.IGNORECASE):
        table.not_null.add(col)
    is_pk = bool(re.search(r"\bPRIMARY\s+KEY\b", attr, re.IGNORECASE))
    if is_pk:
        table.pk_inline = [col]
        table.not_null.add(col)
    if re.search(r"\bUNIQUE\b", attr, re.IGNORECASE):
        table.unique_columns.append((col, is_pk))
    if re.search(r"\bREFERENCES\b", attr, re.IGNORECASE):
        has_on_delete = bool(re.search(r"\bON\s+DELETE\b", attr, re.IGNORECASE))
        table.foreign_keys.append((col, has_on_delete))
    for cm in re.finditer(r"\bCHECK\s*\(", attr, re.IGNORECASE):
        open_pos = attr_text.find("(", cm.start())
        end = find_matching_paren(attr_text[open_pos:]) + open_pos
        table.checks.append((attr_text[open_pos + 1 : end], col))


def try_parse_table(stmt: str) -> Table | None:
    m = re.match(
        r"\s*CREATE\s+(?:TEMP\w*\s+)?TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(.+?)\s*\(",
        stmt,
        re.IGNORECASE | re.DOTALL,
    )
    if not m:
        return None
    name_match = IDENT_RE.match(m.group(1))
    if name_match is None:
        return None
    open_pos = stmt.index("(", name_match.end())
    end = find_matching_paren(stmt[open_pos:]) + open_pos
    table = Table(name=ident_value(name_match.group(1)))
    for item in split_top_level(stmt[open_pos + 1 : end]):
        parse_table_item(item, table)
    return table


def try_parse_index(stmt: str) -> tuple[Index | None, bool]:
    m = re.match(
        r"\s*CREATE\s+(UNIQUE\s+)?INDEX\s+(?:IF\s+NOT\s+EXISTS\s+)?(.+?)\s+ON\s+(.+?)\s*(\(|USING\b)",
        stmt,
        re.IGNORECASE | re.DOTALL,
    )
    if not m:
        return None, False
    name_match = IDENT_RE.match(m.group(2))
    table_match = IDENT_RE.match(m.group(3))
    if name_match is None or table_match is None:
        return None, False
    if m.group(4) != "(":
        return Index(ident_value(name_match.group(1)), ident_value(table_match.group(1)), []), True
    open_pos = stmt.index("(", table_match.end())
    end = find_matching_paren(stmt[open_pos:]) + open_pos
    cols = parse_column_list(stmt[open_pos : end + 1])
    wm = re.search(r"\bWHERE\b(.*)$", stmt[end + 1 :], re.IGNORECASE | re.DOTALL)
    where = wm.group(1).strip() if wm else None
    idx = Index(ident_value(name_match.group(1)), ident_value(table_match.group(1)), cols or [], bool(m.group(1)), where)
    return idx, cols is None


def prefix_of(short: list[str], long: list[str]) -> bool:
    return len(short) <= len(long) and long[: len(short)] == short


def indexes_cover(indexes: list[Index], columns: list[str]) -> bool:
    for idx in indexes:
        if prefix_of(columns, idx.columns) and not (idx.where and "not null" in idx.where.lower()):
            return True
    return False


def enum_ish(column: str) -> bool:
    if not column.lower().endswith("_status"):
        return False
    parts = [p for p in column.lower()[: -len("_status")].split("_") if p]
    return bool(parts) and all(part not in NON_ENUM_WORDS for part in parts)


def single_value(expr: str) -> bool:
    text = expr.strip()
    while text.startswith("(") and find_matching_paren(text) == len(text) - 1:
        text = text[1:-1].strip()
    m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+)$", text, re.IGNORECASE | re.DOTALL)
    if not m:
        return False
    rhs = m.group(2).strip()
    if rhs.startswith("("):
        return False
    return not re.search(r"\b(AND|OR|IN|IS|LIKE|BETWEEN|GLOB|<>|!=|<|>)\b", rhs, re.IGNORECASE)


def check_mentions(expr: str, column: str) -> bool:
    return re.search(r"\b" + re.escape(column) + r"\b", expr, re.IGNORECASE) is not None


def lint(tables: list[Table], indexes: list[Index], label: str, table_lines: dict[str, int]) -> list[Finding]:
    findings: list[Finding] = []

    def add(rule, sev, msg, table=None, column=None):
        findings.append(Finding(rule, sev, msg, label, table, column, table_lines.get(table) if table else None))

    by_table: dict[str, list[Index]] = {}
    for idx in indexes:
        by_table.setdefault(idx.table, []).append(idx)

    for t in tables:
        tidx = by_table.get(t.name, [])
        pk = t.primary_key

        if not pk:
            add("SR001", "ERROR", f"table '{t.name}' has no PRIMARY KEY; rows lack a stable identity for FKs, upserts and replication", t.name)

        seen_unique: set[str] = set()
        for col, _is_pk in t.unique_columns:
            if col in seen_unique:
                add("SR009", "WARN", f"column '{t.name}.{col}' has more than one UNIQUE definition; the duplicate index adds write cost", t.name, col)
            seen_unique.add(col)
            if col not in t.not_null:
                add("SR003", "ERROR", f"UNIQUE column '{t.name}.{col}' is nullable; SQLite compares NULLs as distinct, so uniqueness does not hold", t.name, col)

        for cols in t.unique_tables:
            nullable = [c for c in cols if c not in t.not_null]
            if nullable:
                add("SR003", "ERROR", f"UNIQUE({', '.join(cols)}) on '{t.name}' includes nullable column(s) {nullable}; SQLite treats NULLs as distinct", t.name, nullable[0])

        for idx in tidx:
            if not idx.unique or idx.where or not idx.columns:
                continue
            nullable = [c for c in idx.columns if c not in t.not_null]
            if nullable:
                add("SR003", "ERROR", f"unique index '{idx.name}' covers nullable column {nullable[0]} on '{t.name}'; SQLite compares NULLs as distinct, so multiple NULLs bypass uniqueness", t.name, nullable[0])

        seen_indexes: dict[tuple, str] = {}
        for idx in tidx:
            if not idx.columns:
                continue
            key = (idx.unique, tuple(idx.columns), (idx.where or "").strip().lower())
            if key in seen_indexes:
                add("SR009", "WARN", f"index '{idx.name}' duplicates '{seen_indexes[key]}' on '{t.name}({', '.join(idx.columns)})'", t.name)
            else:
                seen_indexes[key] = idx.name

        for idx in tidx:
            if not idx.columns or idx.where:
                continue
            longer = next(
                (o for o in tidx if o is not idx and o.columns and not o.where
                 and len(o.columns) > len(idx.columns) and prefix_of(idx.columns, o.columns)),
                None,
            )
            if longer is not None:
                add("SR013", "INFO", f"index '{idx.name}' is a leading-column prefix of '{longer.name}' on '{t.name}'; the longer index serves the same prefix scans", t.name)

        for col in pk:
            type_text = t.col_types.get(col, "")
            if type_text and NON_INT_PK_RE.search(type_text):
                add("SR010", "WARN", f"primary key '{t.name}.{col}' uses type '{type_text}'; SQLite wants INTEGER PRIMARY KEY for rowid identity and fast lookups", t.name, col)

        for col in t.columns:
            type_text = t.col_types.get(col, "")
            if type_text.startswith(("text", "varchar", "char", "nvarchar", "clob")):
                tokens = set(col.lower().split("_"))
                if tokens & set(TIMESTAMP_TOKENS):
                    add("SR005", "ERROR", f"column '{t.name}.{col}' is text but its name suggests a timestamp; store epoch INTEGER or ISO-8601 TEXT with an explicit sortable contract", t.name, col)
                elif tokens & set(BOOLEAN_TOKENS):
                    add("SR006", "ERROR", f"column '{t.name}.{col}' is text but its name suggests a boolean; store INTEGER 0/1 with CHECK ({col} IN (0,1))", t.name, col)

        for col in t.columns:
            if not enum_ish(col):
                continue
            checks = [(expr, owner) for expr, owner in t.checks if (owner == "" or owner == col) and check_mentions(expr, col)]
            if not checks:
                add("SR007", "ERROR", f"enum-like column '{t.name}.{col}' has no CHECK constraint; a typo becomes stored state", t.name, col)
                continue
            for expr, _ in checks:
                if single_value(expr) and not re.search(r"\bIN\s*\(", expr, re.IGNORECASE):
                    add("SR008", "INFO", f"CHECK on '{t.name}.{col}' pins a single value ({expr.strip()}); list the full closed domain with IN (...)", t.name, col)
                    break
                if re.search(r"\bOR\b", expr, re.IGNORECASE) and not re.search(r"\bIN\s*\(", expr, re.IGNORECASE):
                    add("SR008", "INFO", f"CHECK on '{t.name}.{col}' uses OR chains; 'IN (...)' is shorter and copy-paste safe", t.name, col)
                    break

        for col, has_on_delete in t.foreign_keys:
            if not indexes_cover(tidx, [col]):
                add("SR004", "ERROR", f"foreign-key column '{t.name}.{col}' has no index with '{col}' leading; FK checks and cascades scan the child table", t.name, col)
            if not has_on_delete:
                add("SR011", "WARN", f"foreign key '{t.name}.{col}' declares no ON DELETE behaviour; the delete path is implicit (NO ACTION)", t.name, col)

        for idx in tidx:
            if len(idx.columns) < 2 or idx.where:
                continue
            lead = idx.columns[0]
            if any(check_mentions(expr, lead) for expr, _ in t.checks):
                add("SR012", "WARN", f"composite index '{idx.name}' on '{t.name}' begins with low-cardinality column '{idx.columns[0]}'; use a partial WHERE or put selective columns first", t.name, idx.columns[0])

    return findings


def analyse_files(files: list[str]) -> tuple[list[Finding], list[dict]]:
    findings: list[Finding] = []
    errors: list[dict] = []
    for path in files:
        with open(path, "r", encoding="utf-8") as fh:
            sql = fh.read()
        statements = split_statements(sql)
        if not statements:
            errors.append({"file": path, "error": "no SQL statements found"})
            continue
        conn = sqlite3.connect(":memory:")
        try:
            conn.executescript(sql)
            conn.execute("PRAGMA foreign_key_check").fetchall()
        except sqlite3.Error as exc:
            errors.append({"file": path, "error": f"SQLite rejected DDL: {exc}"})
            conn.close()
            continue
        conn.close()

        tables: list[Table] = []
        indexes: list[Index] = []
        table_lines: dict[str, int] = {}
        for stmt, line in statements:
            table = try_parse_table(stmt)
            if table is not None:
                tables.append(table)
                table_lines[table.name] = line
                continue
            idx, is_expression = try_parse_index(stmt)
            if idx is not None:
                indexes.append(idx)
                if is_expression:
                    findings.append(Finding("SR100", "INFO", f"index '{idx.name}' uses an expression; static checks skipped for its key columns", path, idx.table, None, line))
        findings.extend(lint(tables, indexes, path, table_lines))
    return findings, errors


def summarize(findings: list[Finding]) -> dict[str, int]:
    counts = {"ERROR": 0, "WARN": 0, "INFO": 0}
    for f in findings:
        counts[f.severity] += 1
    return counts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Static DDL linter for SQLite-backed schema files.")
    parser.add_argument("files", nargs="+", help="SQL DDL file(s) containing CREATE TABLE / CREATE INDEX")
    parser.add_argument("--json", action="store_true", help="emit findings as JSON")
    parser.add_argument("--threshold", choices=("INFO", "WARN", "ERROR"), default="INFO", help="minimum severity to print")
    args = parser.parse_args(argv)

    try:
        findings, errors = analyse_files(args.files)
    except (OSError, UnicodeDecodeError) as exc:
        sys.stderr.write(f"schema_review: cannot read input: {exc}\n")
        return 2

    if errors:
        if args.json:
            print(json.dumps({"errors": errors, "findings": []}, indent=2))
        else:
            for err in errors:
                print(f"ERROR {err['file']}: {err['error']}", file=sys.stderr)
        return 2

    threshold = SEVERITY_RANK[args.threshold]
    visible = sorted(
        (f for f in findings if SEVERITY_RANK[f.severity] >= threshold),
        key=lambda f: (f.file, f.line or 0, -SEVERITY_RANK[f.severity], f.rule),
    )
    summary = summarize(visible)

    if args.json:
        print(json.dumps({"engine": f"SQLite {sqlite3.sqlite_version}", "findings": [f.as_dict() for f in visible], "summary": summary}, indent=2))
    else:
        for f in visible:
            where = f"{f.file}:{f.line}"
            if f.table and f.column:
                where += f" [{f.table}.{f.column}]"
            elif f.table:
                where += f" [{f.table}]"
            print(f"{f.severity:5} {f.rule}  {where}  {f.message}")
        print(f"--- {summary['ERROR']} error(s), {summary['WARN']} warning(s), {summary['INFO']} info across {len(args.files)} file(s) (SQLite {sqlite3.sqlite_version})")

    return 1 if summary["ERROR"] > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
