#!/usr/bin/env python3
"""Structural linter for Yukari requirement specifications.

Reads a Markdown spec and reports structural defects: duplicate IDs, rows
without source/priority/rule/acceptance, Required rows without a linked
AC-NN, acceptance criteria that are not valid Gherkin or link unknown rows,
unmeasured quality words, and malformed open decisions.

Exit codes: 0 = no errors, 1 = errors found, 2 = unreadable input.
Structural only: a clean run never proves correctness or acceptance.
"""

from __future__ import annotations

import argparse
import json
import re
import sys

PRIORITIES = {"required", "next", "deferred", "out"}
REQ_HEADER_COLUMNS = ("id", "source", "priority", "rule", "acceptance")
ID_REQ = re.compile(r"^R-\d{2,}$", re.IGNORECASE)
ID_AC = re.compile(r"^(AC-\d{2,})$", re.IGNORECASE)
ID_OD = re.compile(r"^(OD-\d{1,3})$", re.IGNORECASE)
ID_EX = re.compile(r"^(EX-\d{2,})$", re.IGNORECASE)
REF_REQ = re.compile(r"\bR-\d{2,}\b", re.IGNORECASE)
REF_AC = re.compile(r"\bAC-\d{2,}\b", re.IGNORECASE)
REF_OD = re.compile(r"\bOD-\d{1,3}\b", re.IGNORECASE)
VAGUE = re.compile(
    r"\b(fast|faster|quick|quicker|quickly|reliable|robust|intuitive|seamless|"
    r"scalable|secure|user[- ]friendly|efficient|enterprise[- ]grade|highly available)\b",
    re.IGNORECASE,
)
PERF_TOKEN = re.compile(
    r"(\bp\d{1,2}\b|\bms\b|\bseconds?\b|\bminutes?\b|concurrent|\bload\b|percentile|"
    r"throughput|window|requests per second)",
    re.IGNORECASE,
)
MEASURED = re.compile(
    r"(\bp\d{1,2}\b|\d+(?:\.\d+)?\s?ms\b|percentile|measured|load test|"
    r"\d+\s?concurrent|threshold)",
    re.IGNORECASE,
)


class Spec:
    def __init__(self) -> None:
        self.requirements: dict[str, dict[str, str]] = {}
        self.duplicates: list[str] = []
        self.acs: dict[str, list[str]] = {}
        self.open_decisions: list[str] = []
        self.headings: list[str] = []


def split_row(line: str) -> list[str]:
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|") and not text.endswith("\\|"):
        text = text[:-1]
    return [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", text)]


def is_separator(cells: list[str]) -> bool:
    nonempty = [cell for cell in cells if cell]
    return bool(nonempty) and all(re.fullmatch(r":?-{3,}:?", cell) for cell in nonempty)


def parse(text: str) -> Spec:
    spec = Spec()
    columns: list[str] | None = None
    current_ac: str | None = None
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("|"):
            cells = split_row(line)
            if is_separator(cells):
                continue
            lowered = [cell.lower() for cell in cells]
            if "id" in lowered and all(col in lowered for col in REQ_HEADER_COLUMNS):
                columns = lowered
                current_ac = None
                continue
            first = cells[0].strip("`* ").upper() if cells else ""
            if columns and ID_REQ.match(first):
                row = {name: (cells[i] if i < len(cells) else "") for i, name in enumerate(columns)}
                if first in spec.requirements:
                    spec.duplicates.append(first)
                else:
                    spec.requirements[first] = row
                current_ac = None
                continue
            if ID_EX.match(first):
                current_ac = None
                continue
            if ID_OD.match(first):
                spec.open_decisions.append(first)
                current_ac = None
                continue
            if columns and first and not first.startswith("-"):
                columns = None
            continue
        if not line:
            continue
        columns = None
        heading = re.match(r"^#{1,6}\s+(.*)$", line)
        if heading:
            spec.headings.append(heading.group(1))
            head = heading.group(1).strip("`* ")
            ac = re.match(r"^(AC-\d{2,})\b", head, re.IGNORECASE)
            if ac:
                current_ac = ac.group(1).upper()
                spec.acs.setdefault(current_ac, [])
            else:
                od = re.match(r"^(OD-\d{1,3})\b", head, re.IGNORECASE)
                if od:
                    spec.open_decisions.append(od.group(1).upper())
                current_ac = None
            continue
        if current_ac:
            spec.acs[current_ac].append(line)
    return spec


def gherkin_gaps(text: str) -> list[str]:
    gaps = []
    lines = [line.strip(" \t-*") for line in text.splitlines()]
    for keyword in ("Given", "When", "Then"):
        pattern = re.compile(rf"^`?{keyword}\b\s*:?\s*(.*)$", re.IGNORECASE)
        match = next((pattern.match(line) for line in lines if pattern.match(line)), None)
        if not match or not re.sub(r"[\W_]", "", match.group(1)):
            gaps.append(keyword)
    return gaps


def lint(text: str) -> list[dict]:
    findings: list[dict] = []

    def add(rule: str, severity: str, where: str, message: str) -> None:
        findings.append({"rule": rule, "severity": severity, "where": where, "message": message})

    spec = parse(text)
    if not spec.requirements and not spec.acs:
        add("SPEC-001", "error", "document", "no requirement rows or AC-NN headings found")

    for dup in spec.duplicates:
        add("ID-002", "error", dup, "duplicate requirement ID")

    for rid, row in spec.requirements.items():
        source = row.get("source", "").strip()
        priority_raw = row.get("priority", "").strip()
        priority = priority_raw.lower()
        rule_text = row.get("rule", "").strip()
        acceptance = row.get("acceptance", "").strip()
        if priority and priority not in PRIORITIES:
            add("REQ-003", "error", rid, f"priority '{priority_raw}' is not Required/Next/Deferred/Out")
        if not source or source in {"-", "n/a", "—"}:
            add("REQ-002", "error", rid, "missing source; an unsourced row is a proposal, not Required")
        if not rule_text:
            add("REQ-004", "error", rid, "empty rule cell")
        if not acceptance:
            add("REQ-005", "error", rid, "no acceptance; row cannot be judged pass or fail")
        elif priority == "required" and not REF_AC.search(acceptance):
            add("REQ-006", "error", rid, "Required row acceptance does not name an AC-NN criterion")
        for ref in REF_OD.findall(rule_text + " " + acceptance):
            if not any(ref.upper() == od for od in spec.open_decisions):
                add("REQ-007", "error", rid, f"links unknown open decision {ref.upper()}")
        vague = VAGUE.search(rule_text)
        if priority == "required" and vague:
            needs_measure = not PERF_TOKEN.search(rule_text) or not MEASURED.search(acceptance)
            if needs_measure:
                add("NFR-001", "error", rid,
                    f"unmeasured quality word '{vague.group(1)}'; add metric/load/window or an OD")

    rows_by_ac: dict[str, list[str]] = {acid: [] for acid in spec.acs}
    rids_by_ac: dict[str, list[str]] = {}
    for rid, row in spec.requirements.items():
        for ref in REF_AC.findall(row.get("acceptance", "")):
            rows_by_ac.setdefault(ref.upper(), []).append(rid)
            rids_by_ac.setdefault(ref.upper(), []).append(rid)
    for acid, body_lines in spec.acs.items():
        for ref in REF_REQ.findall("\n".join(body_lines)):
            rows_by_ac[acid].append(ref.upper())
            rids_by_ac.setdefault(acid, []).append(ref.upper())

    for acid, body_lines in spec.acs.items():
        body = "\n".join(body_lines)
        refs = [ref.upper() for ref in REF_REQ.findall(body)]
        if not refs and acid not in rows_by_ac:
            add("AC-001", "error", acid, "criterion links no R-NN requirement in either direction")
        for ref in refs:
            if ref not in spec.requirements:
                add("LINK-002", "error", acid, f"links unknown requirement {ref}")
        for keyword in gherkin_gaps(body):
            add("AC-002", "error", acid, f"missing or empty Gherkin '{keyword}' step")
        if not rids_by_ac.get(acid):
            add("LINK-003", "warning", acid, "no requirement acceptance cell references this criterion")

    for acid, rids in rows_by_ac.items():
        if acid not in spec.acs:
            add("LINK-004", "error", ",".join(rids), f"acceptance references undefined {acid}")

    for od in sorted(set(spec.open_decisions)):
        if not re.search(rf"\b{od}\b", text):
            continue
        in_rule = any(re.search(rf"\b{od}\b", row.get("rule", "") + " " + row.get("acceptance", ""), re.IGNORECASE)
                      for row in spec.requirements.values())
        if not in_rule:
            add("OD-001", "warning", od, "open decision is not referenced by any rule or acceptance cell")
        row_match = re.search(rf"^\|[\s`*]*{od}[\s`*]*\|([^\n]*)$", text, re.MULTILINE | re.IGNORECASE)
        if row_match:
            cells = split_row(row_match.group(0))
            filled = [cell for cell in cells[1:] if re.sub(r"[`*_\s\-—]", "", cell)]
            if len(filled) < 2:
                add("OD-002", "error", od, "open decision row lacks owner or impact/expiry fields")

    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Structural linter for Yukari requirement specs.")
    parser.add_argument("path", help="Markdown spec to lint")
    parser.add_argument("--json", action="store_true", help="emit machine-readable findings")
    args = parser.parse_args(argv)
    try:
        with open(args.path, "r", encoding="utf-8") as handle:
            text = handle.read()
    except OSError as exc:
        print(f"spec_lint: cannot read {args.path}: {exc}", file=sys.stderr)
        return 2
    findings = lint(text)
    errors = sum(1 for item in findings if item["severity"] == "error")
    warnings = len(findings) - errors
    if args.json:
        print(json.dumps({"path": args.path, "errors": errors, "warnings": warnings, "findings": findings}, indent=2))
    else:
        for item in findings:
            print(f"{item['severity'].upper():7} {item['rule']}  {item['where']}: {item['message']}")
        status = "PASS" if errors == 0 else "FAIL"
        print(f"{status}: {errors} error(s), {warnings} warning(s) in {args.path}")
    return 0 if errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())