"""Validate a QA review markdown so its verdict agrees with its matrix.

Rinne (XYN-13) reviews every specialist deliverable against acceptance
criteria. A review carries a matrix with the columns
``Criterion | Test | Result | Evidence`` and one verdict token. This tool
checks the review document itself:

- every criterion row has a test and evidence that resolves to a file under
  ``--evidence-root`` (or command output recorded verbatim in a fenced block);
- result values are in {PASS, FAIL, BLOCKED, NOT_TESTED};
- no PASS row is empty;
- the maker and the reviewer are different people;
- the verdict line exists and is consistent with the rows.

Standard library only. Exit status is 1 when the review is invalid.

Usage (from the competencies directory):

    py -3.13 tools/qa_report_lint.py tools/fixtures/defective_review.md --evidence-root tools/fixtures/evidence
    py -3.13 tools/qa_report_lint.py tools/fixtures/clean_review.md --evidence-root tools/fixtures/evidence --json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

COLUMNS = ("criterion", "test", "result", "evidence")
QA_VERDICTS = ("PASS", "PASS_WITH_LIMITATIONS", "FAIL", "BLOCKED", "NOT_TESTED")
ROW_VERDICTS = ("PASS", "FAIL", "BLOCKED", "NOT_TESTED")
FENCE = re.compile(r"^\s*```")
BLOCK_REF = re.compile(r"^block\s+(\d+)$", re.IGNORECASE)
PATH_REF = re.compile(r"`([^`]+)`")
SEPARATOR = re.compile(r"^:?-{2,}:?$")
PLACEHOLDER = re.compile(r"^(tbd|todo|n/a|na|none|-|\u2014|\u2026|\.\.\.)$", re.IGNORECASE)

# Strings that start a shell-ish command line inside a recorded output block.
COMMAND_TOKENS = (
    "py -3", "python", "pytest", "unittest", "npm", "npx", "pnpm", "yarn",
    "node", "go test", "cargo", "dotnet", "mvn", "gradle", "make", "bash",
    "sh ", "./", "rspec", "phpunit", "deno", "$ ", "ps ", ">",
)


@dataclass
class Row:
    line: int
    criterion: str
    test: str
    result: str
    evidence: str


@dataclass
class Block:
    number: int
    body: str
    lines: list[str]


@dataclass
class Report:
    path: Path
    verdict: str | None = None
    maker: str | None = None
    reviewer: str | None = None
    rows: list[Row] | None = None
    blocks: list[Block] | None = None


@dataclass
class Check:
    ok: bool
    reason: str


def _norm(cell: str) -> str:
    return cell.strip().lower()


def _split_row(line: str) -> list[str]:
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|") and not text.endswith("\\|"):
        text = text[:-1]
    cells, buf, escaped = [], [], False
    for char in text:
        if escaped:
            buf.append(char)
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == "|":
            cells.append("".join(buf).strip())
            buf = []
        else:
            buf.append(char)
    cells.append("".join(buf).strip())
    return cells


def _is_separator(cells: list[str]) -> bool:
    return bool(cells) and all(cell == "" or SEPARATOR.match(cell) for cell in cells)


def _is_placeholder(cell: str) -> bool:
    return PLACEHOLDER.match(cell.strip("`*_ ")) is not None


def _field(text: str, names: tuple[str, ...]) -> str | None:
    pattern = re.compile(
        r"^\s*(?:[-*]\s*)?(?:" + "|".join(names) + r")\s*[:=]\s*`?([^`\s][^`]*)`?\s*$",
        re.IGNORECASE,
    )
    for line in text.splitlines():
        found = pattern.match(line)
        if found:
            return found.group(1).strip()
    return None


def _verdict(text: str) -> str | None:
    pattern = re.compile(r"\bVERDICT\b\s*[:=\-]?\s*\**\s*`?([A-Z_]+)`?", re.IGNORECASE)
    for line in text.splitlines():
        found = pattern.search(line)
        if found and found.group(1).upper() in QA_VERDICTS:
            return found.group(1).upper()
    return None


def _blocks(lines: list[str]) -> list[Block]:
    blocks: list[Block] = []
    index = 0
    while index < len(lines):
        if not FENCE.match(lines[index]):
            index += 1
            continue
        start = index + 1
        end = start
        while end < len(lines) and not FENCE.match(lines[end]):
            end += 1
        body = lines[start:end]
        blocks.append(Block(len(blocks) + 1, "\n".join(body), body))
        index = end + 1
    return blocks


def _executed(block: Block) -> bool:
    """A block records executed output when a command line is followed by output."""
    stripped = [line.strip() for line in block.lines]
    for position, line in enumerate(stripped):
        if not any(token in line.lower() for token in COMMAND_TOKENS):
            continue
        if any(later and not any(token in later.lower() for token in COMMAND_TOKENS) for later in stripped[position + 1:]):
            return True
    return False


def parse(path: Path) -> Report:
    text = path.read_text(encoding="utf-8-sig")
    lines = text.splitlines()
    blocks = _blocks(lines)
    rows: list[Row] = []
    header: list[str] | None = None
    fence_depth_open = False
    index = 0
    while index < len(lines):
        line = lines[index]
        index += 1
        if FENCE.match(line):
            fence_depth_open = not fence_depth_open
            continue
        if fence_depth_open or not line.lstrip().startswith("|"):
            continue
        cells = _split_row(line)
        norm = [_norm(cell) for cell in cells]
        if header is None:
            if len(cells) == len(COLUMNS) and all(column in norm for column in COLUMNS):
                header = norm
            continue
        if _is_separator(cells):
            continue
        if len(cells) != len(COLUMNS):
            continue
        values = dict(zip(header, cells))
        rows.append(Row(
            line=index,
            criterion=values["criterion"].strip(),
            test=values["test"].strip(),
            result=values["result"].strip().upper(),
            evidence=values["evidence"].strip(),
        ))
    return Report(
        path=path,
        verdict=_verdict(text),
        maker=_field(text, ("maker", "made by", "author")),
        reviewer=_field(text, ("reviewer", "reviewed by", "checker")),
        rows=rows,
        blocks=blocks,
    )


def _has_command_output(cell: str) -> bool:
    """An inline fenced snippet on one cell, e.g. ``cmd` output`cmd``."""
    return bool(re.search(r"(py -3|python|pytest|unittest|npm|npx|node|go test|cargo|make|\./)", cell))


def _evidence_problem(cell: str, root: Path, report: Report) -> str | None:
    if not cell or _is_placeholder(cell):
        return "evidence cell is empty"
    root = root.resolve()
    references = [cell, *PATH_REF.findall(cell)]
    for item in references:
        item = item.strip().strip("`*_ ")
        if not item or _is_placeholder(item):
            continue
        block = BLOCK_REF.match(item)
        if block:
            number = int(block.group(1))
            target = next((b for b in report.blocks or [] if b.number == number), None)
            if target is None:
                return f"evidence block {number} does not exist"
            if not _executed(target):
                return f"evidence block {number} has no executed command output"
            return None
        if "://" in item:
            continue
        path = Path(item)
        if path.is_absolute() or re.match(r"^[A-Za-z]:[\\/]", item):
            return f"evidence path {item} is absolute; use a path under --evidence-root"
        if ".." in path.parts:
            return f"evidence path {item} traverses outside the evidence root"
        if root.joinpath(*path.parts).is_file():
            return None
    if _has_command_output(cell):
        return None
    return f"evidence {cell!r} does not reference a file under {root} or a recorded command output block"


def check(report: Report, evidence_root: Path) -> tuple[list[Check], list[dict[str, object]]]:
    checks: list[Check] = []

    def add(rule: str, ok: bool, reason: str) -> None:
        checks.append(Check(ok, f"{rule}: {reason}"))

    rows = report.rows or []
    if not rows:
        add("matrix-present", False, "no '| Criterion | Test | Result | Evidence |' table found")

    row_status: list[dict[str, object]] = []
    bad_lines: list[int] = []
    for row in rows:
        problems: list[str] = []
        if not row.criterion:
            problems.append("criterion is empty")
        if not row.test or _is_placeholder(row.test):
            problems.append("criterion has no test")
        if row.result not in ROW_VERDICTS:
            problems.append(f"result {row.result!r} is not one of {', '.join(ROW_VERDICTS)}")
        evidence = _evidence_problem(row.evidence, evidence_root, report)
        if evidence:
            problems.append(evidence)
        if problems:
            bad_lines.append(row.line)
            for problem in problems:
                add("row", False, f"line {row.line} criterion {row.criterion or '(empty)'!r}: {problem}")
        row_status.append({
            "line": row.line,
            "criterion": row.criterion,
            "result": row.result,
            "ok": not problems,
            "problems": problems,
        })
    add("rows-valid", not bad_lines, "all matrix rows are well formed" if not bad_lines else f"lines with problems: {bad_lines}")

    maker, reviewer = report.maker, report.reviewer
    if maker and reviewer:
        same = maker.strip().lower() == reviewer.strip().lower()
        add("maker-checker", not same, "maker and reviewer are different" if not same else f"maker and reviewer are both {maker!r}")
    else:
        add("maker-checker", False, "review must declare distinct 'Maker:' and 'Reviewer:' fields")

    verdict = report.verdict
    if verdict is None:
        add("verdict-present", False, "no 'VERDICT: <token>' line found")
        return checks, row_status
    add("verdict-present", True, f"verdict {verdict}")

    results = {row.result for row in rows}
    if "FAIL" in results:
        consistent, rule = verdict == "FAIL", "any FAIL row requires verdict FAIL"
    elif "BLOCKED" in results:
        consistent, rule = verdict in ("BLOCKED", "PASS_WITH_LIMITATIONS"), "any BLOCKED row requires BLOCKED or PASS_WITH_LIMITATIONS"
    elif "NOT_TESTED" in results:
        consistent, rule = verdict in ("PASS_WITH_LIMITATIONS", "NOT_TESTED"), "any NOT_TESTED row rules out verdict PASS"
    elif verdict == "PASS":
        consistent, rule = True, "all rows are PASS and the verdict is PASS"
    else:
        consistent, rule = False, "verdict PASS requires every row to be PASS"
    add("verdict-consistent", consistent, rule)
    return checks, row_status


def summarize(checks: list[Check]) -> bool:
    return bool(checks) and all(item.ok for item in checks)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a QA review markdown against its criterion matrix.")
    parser.add_argument("review", type=Path)
    parser.add_argument("--evidence-root", type=Path, required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    if not args.review.is_file():
        print(f"error: review {args.review} does not exist", file=sys.stderr)
        return 1
    report = parse(args.review)
    checks, rows = check(report, args.evidence_root)
    valid = summarize(checks)
    if args.json:
        print(json.dumps({
            "review": str(report.path),
            "verdict": report.verdict,
            "maker": report.maker,
            "reviewer": report.reviewer,
            "valid": valid,
            "checks": [{"ok": item.ok, "reason": item.reason} for item in checks],
            "rows": rows,
        }, indent=2, sort_keys=True))
    else:
        print(f"review: {report.path}")
        print(f"verdict: {report.verdict or '(missing)'}  maker: {report.maker or '(missing)'}  reviewer: {report.reviewer or '(missing)'}  rows: {len(report.rows or [])}")
        for item in checks:
            print(f"  [{'ok' if item.ok else 'FAIL'}] {item.reason}")
        print("RESULT: VALID" if valid else "RESULT: INVALID")
    return 0 if valid else 1


if __name__ == "__main__":
    sys.exit(main())