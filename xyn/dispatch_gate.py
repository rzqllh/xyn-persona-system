"""Verify a recorded Codex dispatch against host-native evidence instead of claims."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any, Iterable

from core.routing.roster import ID_TO_SLUG, get_reviewer_for

PHASES = ("w29", "w30", "w31")
DISPATCH_CLAIMS = {"NATIVE", "DIRECT_PROFILE", "LIVE_PASS", "DISPATCHED"}
CLAIMS = DISPATCH_CLAIMS | {"NOT_DISPATCHED"}
VERDICTS = {"PASS", "PASS_WITH_LIMITATIONS", "FAIL"}
THREAD_ID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")
SHELL_SPLIT = re.compile(r"\s*(?:&&|\|\||[;|])\s*")


class DispatchGateError(ValueError):
    """The ledger or a referenced trace file cannot be evaluated."""


@dataclass
class Finding:
    phase: str
    claim: str
    status: str
    reasons: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {"phase": self.phase, "claim": self.claim, "status": self.status, "reasons": list(self.reasons)}


def _mapping(value: Any, where: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise DispatchGateError(f"{where} must be an object.")
    return value


def _list(value: Any, where: str) -> list[Any]:
    if not isinstance(value, list):
        raise DispatchGateError(f"{where} must be a list.")
    return value


def _text(value: Any, where: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise DispatchGateError(f"{where} must be a non-empty string.")
    return value.strip()


def _sha256(value: Any, where: str) -> str:
    digest = _text(value, where).lower()
    if not SHA256.match(digest):
        raise DispatchGateError(f"{where} must be a lowercase SHA-256 digest.")
    return digest


def _resolve(base: Path, relative: str, where: str) -> Path:
    candidate = Path(relative)
    if candidate.is_absolute() or relative.startswith("/") or re.match(r"^[A-Za-z]:[\\/]", relative):
        return candidate
    pure = PurePosixPath(relative)
    if ".." in pure.parts:
        raise DispatchGateError(f"{where} must not traverse outside the ledger directory.")
    return base.joinpath(*pure.parts)


def _json_line(line: str, where: str) -> Any:
    try:
        return json.loads(line)
    except json.JSONDecodeError as error:
        raise DispatchGateError(f"{where} contains a line that is not JSON: {error}.") from error


def _read_events(path: Path, where: str) -> list[Any]:
    if not path.is_file():
        raise DispatchGateError(f"{where} {path.name} is absent.")
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError as error:
        raise DispatchGateError(f"{where} {path.name} is not UTF-8 text.") from error
    return [_json_line(line, where) for line in lines if line.strip()]


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(65536), b""):
                digest.update(chunk)
    except OSError as error:
        raise DispatchGateError(f"Cannot read {path}: {error}") from error
    return digest.hexdigest()


def _items(events: Iterable[Any], kind: str) -> list[dict[str, Any]]:
    items = []
    for event in events:
        if not isinstance(event, dict):
            raise DispatchGateError("Every trace event must be an object.")
        item = event.get("item")
        if isinstance(item, dict) and item.get("type") == kind:
            items.append(item)
    return items


def _command_outputs(item: dict[str, Any]) -> list[tuple[str, str, bool]]:
    if item.get("status", "completed") != "completed" or item.get("exit_code", 0) != 0:
        return []
    command, output = item.get("command"), item.get("aggregated_output")
    if not isinstance(command, str) or not isinstance(output, str):
        return []
    return [(part, output, item.get("exit_code") == 0) for part in SHELL_SPLIT.split(command) if part.strip()]


def _rollout_outputs(events: Iterable[Any]) -> list[tuple[str, Any]]:
    event_list = list(events)
    outputs_by_call_id: dict[str, Any] = {}
    for event in event_list:
        if isinstance(event, dict) and event.get("type") == "response_item":
            item = event.get("payload")
            if isinstance(item, dict) and item.get("type") in ("custom_tool_call_output", "function_call_output"):
                call_id = item.get("call_id")
                if isinstance(call_id, str) and call_id:
                    outputs_by_call_id[call_id] = item.get("output")

    outputs: list[tuple[str, Any]] = []
    for event in event_list:
        if isinstance(event, dict) and event.get("type") == "response_item":
            item = event.get("payload")
            if isinstance(item, dict) and item.get("type") == "custom_tool_call" and isinstance(item.get("input"), str):
                out = item.get("output")
                if out is None and isinstance(item.get("call_id"), str):
                    out = outputs_by_call_id.get(item["call_id"])
                outputs.append((item["input"], out))
            continue
        item = event.get("item") if isinstance(event, dict) else None
        if isinstance(item, dict) and item.get("type") == "command_execution" and isinstance(item.get("command"), str):
            outputs.append((item["command"], item.get("aggregated_output")))
    return outputs


def _command_reading(events: Iterable[Any], path: str) -> bool:
    return _rollout_reads(_rollout_outputs(events), path)


def _load_run(path: Path) -> dict[str, Any]:
    try:
        return _mapping(json.loads(path.read_text(encoding="utf-8")), "run ledger")
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise DispatchGateError(f"Cannot read run ledger {path.name}: {error}.") from error


def load_ledger(path: Path) -> dict[str, Any]:
    ledger = _load_run(path)
    if ledger.get("schema") != 1:
        raise DispatchGateError("ledger.schema must be 1.")
    return ledger


def _check_child(base: Path, child: dict[str, Any], allowed: set[str], where: str) -> dict[str, Any] | str:
    thread_id = _text(child.get("thread_id"), f"{where}.thread_id").lower()
    if not THREAD_ID.match(thread_id):
        return f"{where}.thread_id is not a canonical thread ID."
    role = _text(child.get("thread_role"), f"{where}.thread_role")
    if role not in ID_TO_SLUG.values():
        return f"{where}.thread_role {role!r} is not a canonical persona slug."
    if allowed and role not in allowed:
        return f"{where}.thread_role {role} is not authorized by the phase."
    source = _mapping(child.get("source"), f"{where}.source")
    if source.get("base") != "codex_home_sessions":
        return f"{where}.source.base must be codex_home_sessions."
    rollout = _resolve(base, _text(source.get("relative_path"), f"{where}.source.relative_path"), f"{where}.source.relative_path")
    if not rollout.is_file():
        return f"{where} rollout {rollout.name} is absent."
    if _sha256_file(rollout) != _sha256(source.get("sha256"), f"{where}.source.sha256"):
        return f"{where} rollout bytes do not match the recorded SHA-256."
    events = _read_events(rollout, where)
    outputs = _rollout_outputs(events)
    if outputs:
        if not _rollout_reads(outputs, f"personas/{role}/competencies/SKILL.md"):
            return f"{where} recorded no successful exec_command read of personas/{role}/competencies/SKILL.md."
    elif not _command_reading(events, f"personas/{role}/competencies/SKILL.md"):
        return f"{where} recorded no completed read of personas/{role}/competencies/SKILL.md."
    turn = child.get("completed_turn")
    return {"thread_id": thread_id, "role": role, "outputs": outputs, "turn": _mapping(turn, f"{where}.completed_turn") if turn is not None else None}


def _check_qa(base: Path, record: dict[str, Any]) -> Finding | str:
    claim = _text(record.get("claim"), "qa.claim")
    if claim not in VERDICTS:
        return f"qa.claim {claim!r} is not a QA verdict."
    maker = _text(record.get("maker"), "qa.maker")
    reviewer = _mapping(record.get("reviewer_thread"), "qa.reviewer_thread")
    raw_expected = get_reviewer_for(maker)
    expected = ID_TO_SLUG.get(raw_expected, raw_expected)
    if reviewer.get("thread_role") != expected:
        return f"qa reviewer {reviewer.get('thread_role')!r} is not the canonical reviewer {expected} for {maker}."
    checked = _check_child(base, reviewer, {expected}, "qa.reviewer_thread")
    if isinstance(checked, str):
        return checked
    turn = checked["turn"]
    if not isinstance(turn, dict):
        return "qa.reviewer_thread has no completed_turn record."
    _sha256(turn.get("body_sha256"), "qa.reviewer_thread.completed_turn.body_sha256")
    if not isinstance(turn.get("body"), str) or turn["body"].count("|") < 2:
        return "qa.reviewer_thread.completed_turn.body lacks a recorded review matrix."
    return Finding("qa", claim, "PASS", [f"{expected} reviewed {maker} in a separate recorded thread."])


def _check_run(base: Path, result: dict[str, Any], allowed: set[str], phase: str) -> Finding | str:
    claim = _text(result.get("claim"), "claim")
    if claim not in CLAIMS:
        return f"claim {claim!r} is not a recognized dispatch claim."
    run = _mapping(result.get("run"), "run")
    parent_id = _text(run.get("parent_thread_id"), "run.parent_thread_id").lower()
    if not THREAD_ID.match(parent_id):
        return "run.parent_thread_id is not a canonical thread ID."
    files = _mapping(run["files"], "run.files") if "files" in run else {}
    reconciliation = files.get("reconciliation")
    record = _mapping(json.loads(_resolve(base, _text(reconciliation, "run.files.reconciliation"), "run.files.reconciliation").read_text(encoding="utf-8")), "reconciliation") if reconciliation is not None else None
    if run.get("trace") is None:
        if claim != "NOT_DISPATCHED" or record is None or not str(record.get("native_persona_dispatch", "")).startswith("NOT_VERIFIED"):
            return "A run without a parent trace must claim NOT_DISPATCHED and bind a controller reconciliation that records NOT_VERIFIED dispatch."
        events: list[Any] = []
    else:
        events = _read_events(_resolve(base, _text(run.get("trace"), "run.trace"), "run.trace"), "run.trace")
    parent_meta_match = False
    fn_outputs_by_call_id: dict[str, Any] = {}
    for event in events:
        if isinstance(event, dict) and event.get("type") == "thread.started" and event.get("thread_id") != parent_id:
            return "run.trace belongs to a different parent thread."
        if isinstance(event, dict) and event.get("type") == "session_meta":
            meta_id = str(event.get("payload", {}).get("id", "")).lower()
            if meta_id:
                if meta_id != parent_id:
                    return "run.trace belongs to a different parent thread."
                parent_meta_match = True
        if isinstance(event, dict) and event.get("type") == "response_item":
            payload_item = event.get("payload")
            if isinstance(payload_item, dict) and payload_item.get("type") == "function_call_output":
                cid = payload_item.get("call_id")
                if isinstance(cid, str) and cid:
                    fn_outputs_by_call_id[cid] = payload_item.get("output")
    spawns = [
        item for item in _items(events, "collab_tool_call")
        if item.get("tool") == "spawn_agent" and item.get("status") == "completed"
        and str(item.get("sender_thread_id", "")).lower() == parent_id
    ]
    if not spawns and parent_meta_match:
        for event in events:
            if isinstance(event, dict) and event.get("type") == "response_item":
                payload_item = event.get("payload")
                if (
                    isinstance(payload_item, dict)
                    and payload_item.get("type") == "function_call"
                    and payload_item.get("name") == "spawn_agent"
                ):
                    cid = payload_item.get("call_id")
                    if isinstance(cid, str) and cid in fn_outputs_by_call_id:
                        spawns.append(payload_item)
    children = [_check_child(base, _mapping(child, "child"), allowed, f"children[{index}]") for index, child in enumerate(_list(result.get("children", []), "children"))]
    problems = [child for child in children if isinstance(child, str)]
    if problems:
        return problems[0]
    if claim == "NOT_DISPATCHED":
        if spawns:
            return "NOT_DISPATCHED claim is contradicted by a recorded spawn_agent call."
        if children:
            return "NOT_DISPATCHED claim is contradicted by a bound child thread while the parent trace shows no spawn."
        return Finding(phase, claim, "PASS_WITH_LIMITATIONS", ["No spawn_agent or bound child exists; the result is not a dispatch."])
    if not spawns:
        return "run.trace has no completed spawn_agent call by the parent thread."
    scripts = [_text(item, "run.files.script") for item in _list(files.get("scripts", []), "run.files.scripts")]
    outputs = _rollout_outputs(events)
    child_outputs = [out for child in children if isinstance(child, dict) for out in child.get("outputs", [])]
    all_outputs = outputs + child_outputs
    commands = [part for item in _items(events, "command_execution") for part, _, success in _command_outputs(item) if success]
    missing = [script for script in scripts if not any(script.lower() in part.lower() for part in commands) and not _rollout_command(all_outputs, script)]
    if missing:
        return f"run.trace has no completed run of the bound command {missing[0]}."
    if record is not None:
        if record.get("native_persona_dispatch", "").split(":", 1)[0] not in DISPATCH_CLAIMS:
            return f"Controller reconciliation records {record.get('native_persona_dispatch')!r}."
    status = "PASS"
    reasons = [f"Observed {len(spawns)} registered spawn_agent call(s) with {len(children)} verified child rollout(s)."]
    qa = result.get("qa")
    if qa is not None:
        outcome = _check_qa(base, _mapping(qa, "qa"))
        if isinstance(outcome, str):
            return outcome
        reasons.extend(outcome.reasons)
        status = outcome.claim
        if outcome.status == "BLOCKED":
            return outcome
    return Finding(phase, claim, status, reasons)

def _tool_payload(text: str) -> Any:
    try:
        return json.loads(text)
    except ValueError:
        return None


def _exec_output(content: Any) -> tuple[str, int] | None:
    """Return the recorded command output and exit status of an exec_command call."""
    if isinstance(content, list):
        parts = [str(block.get("text", "")) for block in content if isinstance(block, dict) and block.get("type") == "input_text"]
        joined = "\n".join(parts)
        return (joined, 0) if joined.strip() else None
    payload = _tool_payload(content) if isinstance(content, str) else None
    if isinstance(payload, dict) and payload.get("status") == "fulfilled" and isinstance(payload.get("value"), dict):
        return str(payload["value"].get("output", "")), int(payload["value"].get("exit_code", 0))
    return (content, 0) if isinstance(content, str) else None


def _rollout_reads(outputs: list[tuple[str, Any]], path: str) -> bool:
    normalized = path.lower().replace("\\", "/")
    for script, content in outputs:
        if normalized not in script.lower().replace("\\", "/"):
            continue
        result = _exec_output(content)
        if result and result[1] == 0 and result[0].strip():
            return True
    return False


def _rollout_command(outputs: list[tuple[str, Any]], script_path: str) -> bool:
    normalized = script_path.lower().replace("\\", "/")
    for script, content in outputs:
        result = _exec_output(content)
        if normalized in script.lower().replace("\\", "/") and result and result[1] == 0:
            return True
    return False


def evaluate(ledger: dict[str, Any], base: Path, phase: str) -> list[Finding]:
    phases = _mapping(ledger.get("phases"), "phases")
    if phase not in phases:
        raise DispatchGateError(f"ledger has no phase block for {phase}.")
    entry = _mapping(phases[phase], f"phases.{phase}")
    allowed = {_text(item, f"phases.{phase}.allow") for item in _list(entry.get("allow"), f"phases.{phase}.allow")}
    findings: list[Finding] = []
    for path in _list(entry.get("ledgers"), f"phases.{phase}.ledgers"):
        results = _mapping(_load_run(_resolve(base, _text(path, "ledger path"), "ledgers")).get("results"), "results")
        for result_id, result in results.items():
            result = _mapping(result, f"{result_id}")
            outcome = _check_run(base, result, allowed, phase)
            if isinstance(outcome, str):
                findings.append(Finding(phase, _text(result.get("claim"), f"{result_id}.claim"), "BLOCKED", [outcome]))
            else:
                findings.append(outcome)
    for manual_id, manual in _mapping(entry.get("manual", {}), f"phases.{phase}.manual").items():
        manual = _mapping(manual, f"{phase}.manual.{manual_id}")
        findings.append(Finding(phase, _text(manual.get("claim"), f"{phase}.manual.{manual_id}.claim"), "PASS_WITH_LIMITATIONS", [str(item) for item in _list(manual.get("reasons"), f"{phase}.manual.{manual_id}.reasons")]))
    return findings


def summarize(findings: list[Finding]) -> str:
    if not findings or any(finding.status == "BLOCKED" for finding in findings):
        return "FAIL"
    if any(finding.status == "PASS_WITH_LIMITATIONS" for finding in findings):
        return "PASS_WITH_LIMITATIONS"
    return "PASS"


def verify(args: argparse.Namespace) -> int:
    ledger = load_ledger(args.ledger)
    base = args.ledger.resolve().parent
    results, verdict = [], "PASS"
    for phase in args.phase:
        try:
            findings = evaluate(ledger, base, phase)
        except DispatchGateError as error:
            findings = [Finding(phase, "NATIVE", "BLOCKED", [str(error)])]
        results.extend(finding.as_dict() for finding in findings)
        phase_verdict = summarize(findings)
        if phase_verdict == "FAIL" or verdict == "FAIL":
            verdict = "FAIL"
        elif phase_verdict == "PASS_WITH_LIMITATIONS":
            verdict = "PASS_WITH_LIMITATIONS"
    print(json.dumps({"schema": 1, "verdict": verdict, "results": results}, indent=2))
    return 0 if verdict != "FAIL" else 1


def add_parser(commands: argparse._SubParsersAction) -> None:
    parser = commands.add_parser("verify-dispatch", help="verify host-native dispatch claims against recorded traces")
    parser.add_argument("ledger", type=Path, help="dispatch ledger JSON")
    parser.add_argument("--phase", action="append", choices=PHASES, required=True, help="phase to verify")
    parser.set_defaults(action=verify)
