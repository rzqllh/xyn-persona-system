"""Expose the shared governance engine to harnesses without running tasks."""
from __future__ import annotations

import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from core.routing.front_door import Tier

from .state import checked_path


GOVERNANCE_DB = ".xyn/governance.db"
TIER_ALIASES = {tier.name.lower(): tier.value for tier in Tier}


def add_gate_parser(commands: argparse._SubParsersAction) -> None:
    gate = commands.add_parser("gate", help="route tasks and check recorded governance evidence")
    gate.set_defaults(action=run_gate)
    actions = gate.add_subparsers(dest="gate_action", required=True)

    route = actions.add_parser("route", help="create a governance run and print its review chain")
    route.add_argument("--tier", required=True)
    route.add_argument("--task", required=True)

    evidence = actions.add_parser("log-evidence", help="record a command result without executing it")
    evidence.add_argument("--run", required=True)
    evidence.add_argument("--cmd", required=True)
    evidence.add_argument("--exit", type=int, required=True)
    evidence.add_argument("--summary", required=True)

    verdict = actions.add_parser("check-verdict", help="check a verdict against one run's evidence")
    verdict.add_argument("--run", required=True)
    verdict.add_argument("--verdict", required=True, help="inline JSON object or path to a JSON file")


def _verdict(value: str) -> dict:
    try:
        result = json.loads(value)
    except json.JSONDecodeError:
        if value.lstrip().startswith(("{", "[")):
            raise
        result = json.loads(Path(value).read_text(encoding="utf-8-sig"))
    if not isinstance(result, dict):
        raise RuntimeError("expected a verdict JSON object")
    return result


def run_gate(args: argparse.Namespace) -> int:
    from core.evidence.ledger import Ledger
    from core.governance.engine import GovernanceEngine, GovernanceError

    root = Path.cwd().resolve()
    path = checked_path(root, GOVERNANCE_DB, internal=True)
    for suffix in ("-wal", "-shm"):
        checked_path(root, f"{GOVERNANCE_DB}{suffix}", internal=True)
    if args.gate_action != "route" and not path.is_file():
        raise RuntimeError("no governance ledger in this workspace; run 'xyn gate route' first")

    try:
        verdict = _verdict(args.verdict) if args.gate_action == "check-verdict" else None
        with closing(Ledger(path)) as ledger:
            engine = GovernanceEngine(ledger)
            if args.gate_action == "route":
                tier = TIER_ALIASES.get(args.tier.lower(), args.tier.upper())
                result = engine.route(tier, args.task)
            elif args.gate_action == "log-evidence":
                result = engine.log_evidence(
                    args.run, command=args.cmd, exit_code=args.exit, summary=args.summary,
                )
            else:
                result = engine.check_verdict(args.run, verdict)
    except (GovernanceError, sqlite3.Error, json.JSONDecodeError) as error:
        raise RuntimeError(str(error)) from error

    print(json.dumps(result, sort_keys=True))
    return int(args.gate_action == "check-verdict" and not result["accepted"])
