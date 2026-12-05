"""Validate an XYN routing / reconciliation plan against the canonical roster.

Standard library only. Offline. Personas are resolved through
``core/routing/roster.py`` (the registry the runtime uses), so a plan cannot
pass with a handle the dispatcher would reject. The reviewer for each maker
is compared against ``roster.get_reviewer_for``; every other rule is a
governance invariant from ``xyn-orchestrate.contract.md``.

Exit: 0 no errors, 1 errors found, 2 unreadable or malformed input / roster.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

VERDICTS = ("PASS", "PASS_WITH_LIMITATIONS", "FAIL", "BLOCKED", "NOT_TESTED")
ADVANCING = ("PASS", "PASS_WITH_LIMITATIONS")
EXECUTION_MODES = ("NATIVE", "DIRECT_PROFILE", "ASSISTED", "NOT_VERIFIED")
REVIEWER_STATUSES = ("CANONICAL", "PROVISIONAL")
MAX_SUPPORT = 2


def find_repo_root(start: Path) -> Path:
    for candidate in (start, *start.parents):
        if (candidate / "core" / "routing" / "roster.py").is_file() and (
            candidate / "personas" / "registry.json"
        ).is_file():
            return candidate
    raise SystemExit("dispatch_plan_lint: cannot locate repo root (core/routing/roster.py)")


def load_roster(root: Path):
    sys.path.insert(0, str(root))
    from core.routing import roster  # noqa: PLC0415

    return roster


def text(value) -> bool:
    return isinstance(value, str) and value.strip() != ""


def as_list(value) -> list:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def norm(roster, raw):
    return roster.normalize_profile_id(raw) if isinstance(raw, str) and raw.strip() else None


def lint(plan, roster) -> dict:
    errors: list = []
    warnings: list = []
    reviewer_status: list = []

    def err(code, where, message):
        errors.append({"code": code, "where": where, "message": message})

    def warn(code, where, message):
        warnings.append({"code": code, "where": where, "message": message})

    def record_status(where, value):
        if isinstance(value, str) and value.strip():
            reviewer_status.append((where, value.strip()))

    if not isinstance(plan, dict):
        err("SCHEMA-001", "plan", "plan root must be a JSON object")
        return _result(errors, warnings, reviewer_status, 0, 0)

    task = plan.get("task")
    if isinstance(task, dict):
        record_status("task", task.get("reviewer_status"))
    record_status("plan", plan.get("reviewer_status"))

    waves = plan.get("waves", [])
    if not isinstance(waves, list):
        err("SCHEMA-003", "waves", "waves must be a list")
        waves = []

    makers: dict = {}
    wave_ids: set = set()

    for i, wave in enumerate(waves):
        ww = f"waves[{i}]"
        if not isinstance(wave, dict):
            err("SCHEMA-004", ww, "wave must be an object")
            continue
        wid = wave.get("id")
        if not text(wid):
            err("SCHEMA-005", ww, "wave is missing an id")
            wid = f"<wave {i}>"
        elif wid in wave_ids:
            err("WAVE-003", ww, f"duplicate wave id {wid!r}")
        wave_ids.add(wid)
        record_status(ww, wave.get("reviewer_status"))

        members: list = []
        lead_raw = wave.get("lead")
        lead = None
        if not text(lead_raw):
            err("WAVE-001", f"{ww}.lead", "wave has no lead")
        elif lead_raw.strip().lower() == "lead":
            err("PERSONA-001", f"{ww}.lead", "'lead' is a placeholder, not a canonical persona")
        else:
            lead = norm(roster, lead_raw)
            if lead is None:
                err("PERSONA-001", f"{ww}.lead", f"lead {lead_raw!r} is not a canonical persona")
            else:
                members.append(lead)

        support_raw = as_list(wave.get("support"))
        if not isinstance(wave.get("support"), (list, type(None))):
            err("SCHEMA-006", f"{ww}.support", "support must be a list")
        if len(support_raw) > MAX_SUPPORT:
            err("WAVE-SUPPORT-COUNT", f"{ww}.support",
                f"{len(support_raw)} support specialists; at most {MAX_SUPPORT} permitted")
        resolved_support = []
        for j, raw in enumerate(support_raw):
            if not text(raw):
                err("SCHEMA-006", f"{ww}.support[{j}]", "empty support entry")
                continue
            who = norm(roster, raw)
            if who is None:
                err("PERSONA-002", f"{ww}.support[{j}]", f"support {raw!r} is not a canonical persona")
                continue
            resolved_support.append(who)
        members.extend(resolved_support)
        if lead is not None and len(members) > 1 + MAX_SUPPORT:
            err("WAVE-TOO-MANY", ww, f"wave has {len(members)} personas (one lead + {len(members) - 1} support)")
        if len(set(members)) != len(members):
            err("WAVE-DUPLICATE", ww, f"duplicate persona in wave: {members}")
        for j, extra in enumerate(as_list(wave.get("extra_leads") or wave.get("extra_lead"))):
            if text(extra):
                err("WAVE-LEAD-COUNT", f"{ww}.extra_leads[{j}]", f"additional lead {extra!r}; one lead per wave")

        deliverables = wave.get("deliverables", [])
        if not isinstance(deliverables, list):
            err("SCHEMA-007", f"{ww}.deliverables", "deliverables must be a list")
            deliverables = []
        for j, d in enumerate(deliverables):
            dw = f"{ww}.deliverables[{j}]"
            if not isinstance(d, dict):
                err("SCHEMA-008", dw, "deliverable must be an object")
                continue
            did = str(d.get("id") or f"{wid}#{j}")
            maker_raw = d.get("maker")
            maker = norm(roster, maker_raw)
            if maker is None:
                err("DELIVERABLE-001", f"{dw}.maker", f"maker {maker_raw!r} is not a canonical persona")
            else:
                if did in makers:
                    err("DELIVERABLE-002", f"{dw}.id", f"duplicate deliverable id {did!r}")
                makers[did] = maker
                if members and maker not in members:
                    err("WAVE-MAKER-NOT-MEMBER", f"{dw}.maker",
                        f"maker {maker_raw!r} is not a member of wave {wid!r}")
            _check_reviewers(roster, err, dw, d, maker, members, wave_has_members=bool(members))
            _check_verdict(err, dw, d)
            record_status(dw, d.get("reviewer_status"))

        for j, x in enumerate(as_list(wave.get("execution"))):
            _check_execution(err, f"{ww}.execution[{j}]", x)

    for i, rec in enumerate(as_list(plan.get("reconciliations"))):
        rw = f"reconciliations[{i}]"
        if not isinstance(rec, dict):
            err("SCHEMA-009", rw, "reconciliation must be an object")
            continue
        did = rec.get("deliverable")
        maker = makers.get(did)
        if maker is None:
            err("DELIVERABLE-002", f"{rw}.deliverable", f"deliverable {did!r} is not defined in any wave")
        _check_reviewers(roster, err, rw, rec, maker, [], wave_has_members=False)
        _check_verdict(err, rw, rec)
        record_status(rw, rec.get("reviewer_status"))

    for i, m in enumerate(as_list(plan.get("execution"))):
        _check_execution(err, f"execution[{i}]", m)

    return _result(errors, warnings, reviewer_status, len(waves), len(makers))


def _check_reviewers(roster, err, where, item, maker, members, wave_has_members):
    rev_raw = item.get("reviewer")
    rev = norm(roster, rev_raw)
    if rev is None:
        err("CHECKER-003", f"{where}.reviewer", f"reviewer {rev_raw!r} is not a canonical persona")
    elif maker is not None:
        expected = roster.get_reviewer_for(maker)
        if rev != expected:
            err("CHECKER-001", f"{where}.reviewer",
                f"reviewer {rev_raw!r} != get_reviewer_for({maker!r}) = {expected!r}")
    if maker is not None and rev == maker:
        err("CHECKER-002", f"{where}.reviewer", "maker reviews their own deliverable")
    if wave_has_members and rev is not None and rev in members and rev != maker:
        err("CHECKER-IS-WAVE-MEMBER", f"{where}.reviewer",
            f"reviewer {rev_raw!r} is a maker in the same wave; support cannot be the checker")

    for k, r in enumerate(as_list(item.get("reviewers"))):
        rn = norm(roster, r)
        if rn is None:
            err("CHECKER-003", f"{where}.reviewers[{k}]", f"{r!r} is not a canonical persona")
        elif maker is not None and rn == maker:
            err("CHECKER-002", f"{where}.reviewers[{k}]", "maker appears in reviewers")
        elif wave_has_members and rn in members:
            err("CHECKER-IS-WAVE-MEMBER", f"{where}.reviewers[{k}]", "wave member listed as reviewer")


def _check_verdict(err, where, item):
    verdict = item.get("verdict")
    if verdict not in VERDICTS:
        err("VERDICT-001", f"{where}.verdict", f"verdict {verdict!r} not in {list(VERDICTS)}")
    elif verdict not in ADVANCING and not text(item.get("reason")):
        err("VERDICT-002", f"{where}.reason", f"verdict {verdict} requires a non-empty reason")


def _check_execution(err, where, item):
    if isinstance(item, str):
        if item not in EXECUTION_MODES:
            err("EXEC-003", where, f"mode {item!r} not in {list(EXECUTION_MODES)}")
        return
    if not isinstance(item, dict):
        err("SCHEMA-010", where, "execution entry must be an object or mode string")
        return
    mode = item.get("mode")
    if mode not in EXECUTION_MODES:
        err("EXEC-003", f"{where}.mode", f"mode {mode!r} not in {list(EXECUTION_MODES)}")
        return
    if mode == "NATIVE":
        if not text(item.get("child_thread_id")):
            err("EXEC-001", f"{where}.child_thread_id", "NATIVE requires a non-empty child_thread_id")
        if not text(item.get("trace_path")):
            err("EXEC-002", f"{where}.trace_path", "NATIVE requires a non-empty trace_path")


def _result(errors, warnings, reviewer_status, waves, deliverables):
    statuses = sorted({s for _, s in reviewer_status})
    for where, status in reviewer_status:
        if status not in REVIEWER_STATUSES:
            errors.append({"code": "REVIEWER-STATUS-002", "where": where,
                           "message": f"reviewer_status {status!r} not in {list(REVIEWER_STATUSES)}"})
        elif status == "PROVISIONAL":
            warnings.append({"code": "REVIEWER-STATUS-001", "where": where,
                             "message": "reviewer mapping PROVISIONAL (D-5 unresolved); cannot be reported as verified"})
    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "summary": {"waves": waves, "deliverables": deliverables, "reviewer_status": statuses},
    }


def render(result, path, as_json):
    if as_json:
        return json.dumps({"plan": path, **result}, indent=2)
    lines = [f"plan: {path}"]
    for item in result["errors"]:
        lines.append(f"ERROR   {item['code']:<24} {item['where']}: {item['message']}")
    for item in result["warnings"]:
        lines.append(f"WARNING {item['code']:<24} {item['where']}: {item['message']}")
    s = result["summary"]
    verdict = "PASS" if result["ok"] else "FAIL"
    tail = f"waves={s['waves']} deliverables={s['deliverables']}"
    if s["reviewer_status"]:
        tail += " reviewer_status=" + ",".join(s["reviewer_status"])
    return "\n".join(lines + [f"{verdict}: {len(result['errors'])} error(s), {len(result['warnings'])} warning(s); {tail}"])


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate an XYN dispatch/routing/reconciliation plan JSON.")
    parser.add_argument("plan", help="path to plan JSON")
    parser.add_argument("--json", action="store_true", help="emit a JSON report")
    parser.add_argument("--repo", help="repository root (auto-detected from this script)")
    args = parser.parse_args(argv)

    root = Path(args.repo).resolve() if args.repo else find_repo_root(Path(__file__).resolve())
    try:
        roster = load_roster(root)
    except Exception as exc:  # noqa: BLE001
        sys.stderr.write(f"dispatch_plan_lint: cannot load roster: {exc}\n")
        return 2
    try:
        raw = Path(args.plan).read_text(encoding="utf-8")
    except OSError as exc:
        sys.stderr.write(f"dispatch_plan_lint: cannot read plan: {exc}\n")
        return 2
    try:
        plan = json.loads(raw)
    except ValueError as exc:
        sys.stderr.write(f"dispatch_plan_lint: malformed JSON: {exc}\n")
        return 2

    result = lint(plan, roster)
    print(render(result, args.plan, args.json))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())