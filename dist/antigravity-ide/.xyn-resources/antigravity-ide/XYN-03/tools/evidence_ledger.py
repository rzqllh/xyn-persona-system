#!/usr/bin/env python3
"""Deterministic structural checker for a research note and its source ledger.

Validates that claims resolve to typed sources, that sources are complete,
that primary-supported claims do not rest only on secondary sources, that
contradictions are declared, that each claim carries a valid confidence
label, and that Observed claims cite a direct locator.

Standard library only. Exits 0 when no errors are found, 1 when errors are
found, 2 when an input cannot be read or parsed.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

CONFIDENCE = ("high", "medium", "low", "unknown")
STATES = {"observed": "Observed", "inference": "Inference",
          "proposal": "Proposal", "unknown": "Unknown"}
SOURCE_TYPES = ("primary", "secondary")
DATE_RE = re.compile(r"\d{4}(?:-\d{2}(?:-\d{2})?)?")
LOCATOR_RE = re.compile(r"(?i)(://|@[0-9a-z]|[#/\\]|\b(?:v|version|rev|rev\.|commit|sha|p\.)\s*\d|\bline\s+\d)")
EPHEMERAL_RE = re.compile(r"(?i)(within \d+ (?:hour|day)s?|\b(?:today|yesterday|now|recent|recently|current|currently|latest|new|newest|just)\b)")
FIELD_RE = re.compile(r"^([A-Za-z][A-Za-z0-9 _-]*?)\s*:\s*(.*)$")
CLAIM_START_RE = re.compile(r"^CLAIM\s*:?\s*(\S+)?\s*$", re.IGNORECASE)
CONTRA_START_RE = re.compile(r"^CONTRADICTION\s*:?\s*(\S+)?\s*$", re.IGNORECASE)
CUT_RE = re.compile(r"[;,]")


class InputError(Exception):
    pass


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def split_ids(value: str) -> list[str]:
    if not value:
        return []
    ids = [p.strip().strip("`") for p in CUT_RE.split(value)]
    return [i for i in ids if i and norm(i) not in {"-", "n/a", "none"}]


def is_blank(value: str | None) -> bool:
    return value is None or not value.strip() or norm(value) in {"-", "n/a", "none", "tbd", "unknown?"}


def is_date(value: str | None) -> bool:
    return value is not None and DATE_RE.search(value) is not None


def _split_row(line: str) -> list[str]:
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    cells, cur, escaping = [], [], False
    for ch in body:
        if escaping:
            cur.append(ch)
            escaping = False
        elif ch == "\\":
            escaping = True
        elif ch == "|":
            cells.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    cells.append("".join(cur).strip())
    return cells


def _heading(cells: list[str]) -> list[str]:
    return [re.sub(r"[^a-z0-9]+", "-", c.strip().lower()).strip("-") for c in cells]


def _tables(text: str):
    lines = text.splitlines()
    i = 0
    while i < len(lines) - 1:
        line = lines[i].strip()
        sep = lines[i + 1].strip()
        if (line.startswith("|") and sep.startswith("|")
                and "-" in sep and re.fullmatch(r"[|\s:\-]+", sep)):
            header = _heading(_split_row(line))
            rows, j = [], i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                rows.append((j + 1, _split_row(lines[j])))
                j += 1
            yield header, rows
            i += 2
        else:
            i += 1


def table_records(text: str, require: tuple[str, ...], exact: tuple[str, ...] = ()) -> list[dict]:
    records = []
    for header, rows in _tables(text):
        if exact:
            rows = rows_with(header, rows, *exact)
            if not rows:
                continue
        names = {n for n in header if n}
        if not all(r in names for r in require):
            continue
        for lineno, cells in rows:
            rec = {"__line__": lineno}
            for idx, name in enumerate(header):
                if name and name not in rec:
                    rec[name] = cells[idx] if idx < len(cells) else ""
            records.append(rec)
    return records


def rows_with(header: list[str], rows, *exact: str) -> list[tuple[int, list[str]]]:
    if not all(name in header for name in exact):
        return []
    return rows


def pick(rec: dict, *keys: str) -> str | None:
    for key in keys:
        for name, value in rec.items():
            if name == "__line__":
                continue
            if name == key or name.startswith(key + "-") or name.endswith("-" + key):
                return value
    return None


def block_records(text: str, start_re: re.Pattern) -> list[dict]:
    records, cur, last = [], None, None
    for lineno, raw in enumerate(text.splitlines(), 1):
        match = start_re.match(raw.strip())
        if match:
            if cur is not None:
                records.append(cur)
            cur = {"id": match.group(1) or "", "__line__": lineno}
            last = None
            continue
        if cur is None:
            continue
        if not raw.strip():
            last = None
            continue
        field = FIELD_RE.match(raw)
        if field:
            last = norm(field.group(1)).replace(" ", "-")
            cur[last] = field.group(2).strip()
        elif raw.startswith((" ", "\t")) and last:
            cur[last] = (cur[last] + " " + raw.strip()).strip()
        else:
            last = None
    if cur is not None:
        records.append(cur)
    return records


def load_sources(path: Path) -> list[dict]:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise InputError(f"{path}: cannot read: {exc}") from exc
    sources: list[dict] = []
    if path.suffix.lower() == ".json" or text.lstrip().startswith(("{", "[")):
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise InputError(f"{path}: invalid JSON: {exc}") from exc
        items = data.get("sources", []) if isinstance(data, dict) else data
        if not isinstance(items, list):
            raise InputError(f"{path}: expected a list or an object with a 'sources' list")
        for idx, item in enumerate(items):
            if not isinstance(item, dict):
                raise InputError(f"{path}: source #{idx} is not an object")
            rec = {norm(k).replace(" ", "-"): ("" if v is None else str(v)) for k, v in item.items()}
            rec["__line__"] = None
            sources.append(rec)
    else:
        for rec in table_records(text, ("id", "locator")):
            if pick(rec, "type") is None and pick(rec, "contradiction", "contradicts") is not None:
                continue
            sources.append(rec)
    if not sources:
        raise InputError(f"{path}: no source rows found (expected a table or JSON with id/locator)")
    return sources


def load_note(path: Path) -> tuple[list[dict], list[dict]]:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise InputError(f"{path}: cannot read: {exc}") from exc
    claims = block_records(text, CLAIM_START_RE)
    for rec in claims:
        rec.setdefault("claim", "")
    for rec in table_records(text, ("claim", "source")):
        if pick(rec, "type") is not None or pick(rec, "locator") is not None and pick(rec, "claim") is None:
            continue
        if pick(rec, "claim") in (None, "", norm("claim")):
            continue
        claims.append(rec)
    contradictions = block_records(text, CONTRA_START_RE)
    for rec in table_records(text, ("contradiction", "claims"), exact=("contradiction", "claims", "status")):
        if pick(rec, "type") is not None or "contradiction" not in rec:
            continue
        contradictions.append({
            "id": pick(rec, "contradiction") or "",
            "claims": pick(rec, "claims", "claim") or "",
            "status": pick(rec, "status") or "",
            "test": pick(rec, "test", "discriminating", "discriminating-test") or "",
            "__line__": rec.get("__line__"),
        })
    if not claims:
        raise InputError(f"{path}: no claims found (expected CLAIM: blocks or a table with claim/source columns)")
    return claims, contradictions


def check(note: Path, ledger: Path) -> dict:
    claims, contradictions = load_note(note)
    sources = load_sources(ledger)
    errors: list[dict] = []
    warnings: list[dict] = []

    def err(code, item, message):
        errors.append({"code": code, "item": item, "message": message})

    def warn(code, item, message):
        warnings.append({"code": code, "item": item, "message": message})

    source_types: dict[str, str] = {}
    seen_sources, primary_exists = set(), False
    for rec in sources:
        sid = (pick(rec, "id") or "").strip() or "<missing id>"
        label = f"source {sid}"
        if sid in seen_sources:
            err("SRC-002", label, "duplicate source id")
        seen_sources.add(sid)
        stype = norm(pick(rec, "type") or "")
        if stype not in SOURCE_TYPES:
            err("SRC-001", label, f"type must be primary/secondary; got {pick(rec, 'type')!r}")
            stype = ""
        elif stype == "primary":
            primary_exists = True
        source_types[sid] = stype
        if is_blank(pick(rec, "locator")):
            err("SRC-004", label, "missing locator (URL or resolvable path/commit/anchor)")
        for key in ("date", "accessed"):
            if not is_date(pick(rec, key)):
                err("SRC-003", label, f"missing or malformed {key} (expected a date like YYYY-MM-DD)")

    claim_ids: set[str] = set()
    for idx, rec in enumerate(claims):
        cid = (rec.get("id") or "").strip() or f"<claim #{idx + 1}>"
        if rec.get("id"):
            if cid in claim_ids:
                err("CLAIM-001", cid, "duplicate claim id")
            claim_ids.add(cid)
        else:
            warn("CLAIM-008", cid, f"claim has no stable id; assign C-NN ({rec.get('claim', '')[:60]!r})")

        refs = split_ids((pick(rec, "sources", "source") or "").strip("[]()"))
        if not refs:
            err("CLAIM-002", cid, "claim has no source id")
        for ref in refs:
            if ref not in source_types:
                err("CLAIM-003", cid, f"references unknown source {ref!r}")

        conf = norm(pick(rec, "confidence") or "")
        if conf not in CONFIDENCE:
            err("CLAIM-004", cid, f"confidence must be one of {', '.join(CONFIDENCE)}; got {pick(rec, 'confidence')!r}")

        raw_state = pick(rec, "state") or ""
        state = STATES.get(norm(raw_state))
        if state is None:
            err("CLAIM-005", cid, f"state must be Observed/Inference/Proposal/Unknown; got {raw_state!r}")
        locator = pick(rec, "locator") or ""
        if state == "Observed":
            if is_blank(locator):
                err("CLAIM-006", cid, "Observed claim needs a direct locator")
            elif not LOCATOR_RE.search(locator):
                warn("CLAIM-009", cid, f"Observed locator {locator!r} is not a resolvable path/URL/anchor")
        if state == "Unknown" and conf not in {"unknown", ""}:
            warn("CLAIM-010", cid, f"Unknown claim carries confidence {conf!r}; expect 'unknown'")

        valid_refs = [r for r in refs if r in source_types]
        if valid_refs and primary_exists and all(source_types.get(r) == "secondary" for r in valid_refs):
            warn("PRIMARY-EXISTS", cid,
                 "supported only by secondary sources while primary sources exist; "
                 "cite the primary or justify the secondary as the owning source")

        text = rec.get("claim", "")
        if conf == "high" and EPHEMERAL_RE.search(text) and not DATE_RE.search(text):
            warn("CLAIM-007", cid, "high confidence on a time-sensitive claim without a date/version in the text")

    pairs = set()
    for rec in claims:
        cid = (rec.get("id") or "").strip()
        for ref in split_ids(pick(rec, "contradicts") or ""):
            if ref == cid or ref not in claim_ids:
                err("CONTRA-003", cid or "<claim>", f"contradicts unknown claim {ref!r}")
                continue
            pairs.add(frozenset({cid, ref}))

    declared = set()
    for rec in contradictions:
        kid = (rec.get("id") or "<contradiction>").strip()
        involved = split_ids(pick(rec, "claims", "claim") or "")
        status = norm(pick(rec, "status") or "")
        if len(involved) != 2:
            err("CONTRA-001", kid, "contradiction must name exactly two claim ids")
            continue
        for ref in involved:
            if ref not in claim_ids:
                err("CONTRA-003", kid, f"unknown claim {ref!r}")
        if status not in {"open", "resolved"}:
            err("CONTRA-002", kid, f"status must be 'open' or 'resolved'; got {pick(rec, 'status')!r}")
        elif status == "open" and is_blank(pick(rec, "test", "discriminating-test")):
            warn("CONTRA-004", kid, "open contradiction has no discriminating test")
        declared.add(frozenset(involved))

    for pair in sorted(pairs, key=lambda p: sorted(p)):
        if pair not in declared:
            warn("CONTRA-005", ", ".join(sorted(pair)),
                 "claims contradict each other but no contradiction record declares the conflict")

    return {
        "note": note.name,
        "ledger": ledger.name,
        "counts": {"claims": len(claims), "sources": len(sources), "contradictions": len(contradictions)},
        "errors": errors,
        "warnings": warnings,
        "pass": not errors,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("note", help="research note markdown (CLAIM: blocks or a claim/source table)")
    parser.add_argument("--ledger", required=True, help="source ledger (JSON or markdown table)")
    parser.add_argument("--json", action="store_true", help="emit a single JSON object")
    args = parser.parse_args(argv)
    try:
        result = check(Path(args.note), Path(args.ledger))
    except (OSError, InputError) as exc:
        if args.json:
            print(json.dumps({"error": str(exc), "pass": False}, sort_keys=True))
        else:
            print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        c = result["counts"]
        print(f"{'PASS' if result['pass'] else 'FAIL'}: {len(result['errors'])} error(s), "
              f"{len(result['warnings'])} warning(s) ({c['claims']} claim(s), {c['sources']} source(s), "
              f"{c['contradictions']} contradiction(s)) note={args.note} ledger={args.ledger}")
        for kind in ("errors", "warnings"):
            for item in result[kind]:
                print(f"  [{kind[:-1].upper()}] {item['code']} {item['item']}: {item['message']}")
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
