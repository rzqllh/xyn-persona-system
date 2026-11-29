"""Compile the review and blocking policy from the Bible and persona runtime."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path("docs/bible/xyn_governance.md")
DESTINATION = Path("core/governance/governance.json")


def section(source: str, number: str) -> str:
    heading = re.search(rf"(?m)^### {re.escape(number)}\. ", source)
    if heading is None:
        raise ValueError(f"Missing governance section {number}")
    return re.split(r"(?m)^#{2,3} ", source[heading.end():], maxsplit=1)[0]


def compile_policy(root: Path) -> dict:
    source = (root / SOURCE).read_text(encoding="utf-8")
    profiles = {
        row["id"]: row for path in sorted((root / "personas").glob("*/runtime.json"))
        if (row := json.loads(path.read_text(encoding="utf-8")))
    }
    if len(profiles) != 21:
        raise ValueError("Governance requires all 21 runtime profiles.")
    hard_veto = dict(re.findall(r"(?m)^\d+\. \*\*.*?\x60(XYN-\d+)\x60.*?\*\* (.+)$", section(source, "3.1")))
    runtime_veto = {key for key, row in profiles.items() if row["authority_tier"] == "hard_veto"}
    if len(hard_veto) != 4 or hard_veto.keys() != runtime_veto:
        raise ValueError("Bible Hard Veto holders and runtime authority disagree.")

    blocks = {
        key: row["veto_or_block_scope"] for key, row in profiles.items()
        if row["authority_tier"] == "domain_block"
    }
    stage4_tokens = re.findall(r"\| \*\*\x60([^\x60]+)\x60\*\* \|", section(source, "2.4"))
    if stage4_tokens != ["PASS-to-Handler", "BOUNCE", "DECISION-REQUEST"]:
        raise ValueError("Unexpected Stage 4 contract.")
    tiers = {
        tier: [int(stage) for stage in re.findall(r"Stage (\d)", route.replace("Build Chain", "Stage 1"))]
        for tier, route in re.findall(r"(?m)^\[(TIER_.+?)\](.+)$", section(source, "5.1"))
    }
    dag = section(source, "5.2")
    build_chains = {
        key: {"label": label, "participants": [f"XYN-{n}" for n in re.findall(r"\((\d\d)(?: [^)]+)?\)", path)], "sequence": path}
        for key, label, path in re.findall(r'Chain (1[A-E]): ([^\\]+)\\n([^"]+)', dag)
    }
    if len(build_chains) != 5 or any(not chain["participants"] for chain in build_chains.values()):
        raise ValueError("Expected five Bible build chains with participants.")

    stage_roles = {}
    for stage in (0, 2, 3, 4, 6):
        description = re.search(rf'S{stage}\["[^"]+"\]', dag)
        if description is None:
            raise ValueError(f"Missing Stage {stage} role declarations.")
        stage_roles[str(stage)] = [
            f"XYN-{number}" for number in re.findall(r"(?<!\d)(0[1-9]|1[0-9]|2[01])(?!\d)", description[0])
        ]
    # The diagram puts Mayu on a distinct incident branch.
    incident_checker = stage_roles["2"].pop()
    if not re.search(rf"Forensic Incident Branch.*?Mayu|Mayu \(\x60{incident_checker[-2:]}\x60\).*?Forensic Incident Branch", dag, re.DOTALL):
        raise ValueError("Missing Stage 2 incident branch.")
    stage_roles["5"] = ["HANDLER"]
    admission_source = section(source, "2.3")
    admission_roles = ("XYN-13", "XYN-18")
    if any(role not in admission_source or profiles[role]["authority_tier"] != "none" for role in admission_roles):
        raise ValueError("Admission checker scope conflicts with the Bible or Amendment v1.3.")
    emergency = re.findall(r"(?m)^\d+\. (.+)$", section(source, "3.4"))
    if len(emergency) != 3 or any(role not in line for role, line in zip(("XYN-01", "XYN-14", "XYN-18"), emergency)):
        raise ValueError("Missing emergency authorization, audit, or debt-ledger requirements.")

    release_tokens = {
        issuer: token for token, issuer in re.findall(
            r"\x60([A-Z0-9_]+)\x60.+?\x60(XYN-\d+)\x60", section(source, "3.3")
        )
    }
    if release_tokens != {"XYN-10": "INFRA_ROLLBACK_READY", "XYN-21": "PERF_A11Y_PASS"}:
        raise ValueError("Missing the two required Stage 3 release tokens.")
    if sorted(tiers) != ["TIER_1_PATCH", "TIER_2_FEATURE", "TIER_3_RELEASE"]:
        raise ValueError("Missing a Bible routing tier.")
    return {
        "schema_version": 1,
        "sources": [SOURCE.as_posix(), "personas/*/runtime.json", "docs/contract/AMENDMENT-v1.3.md"],
        "hard_veto": hard_veto,
        "domain_block": blocks,
        "tiers": tiers,
        "build_chains": build_chains,
        "stage_roles": stage_roles,
        "incident_checker": incident_checker,
        "stage4_tokens": stage4_tokens,
        "admission_checkers": dict(zip(admission_roles, ("qa_certificate", "decision_ledger"))),
        "release_tokens": release_tokens,
        "break_glass": {
            "approvers": ["XYN-01", "HANDLER"],
            "post_hoc_audit_by": "XYN-14",
            "debt_ledger_by": "XYN-18",
            "source_rules": emergency,
        },
        "reviewers": {
            key: {"chain": row["chain"], "candidates": row["reviewers"],
                  "status": row.get("reviewers_status", "ACTIVE")}
            for key, row in profiles.items()
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = ROOT / DESTINATION
    expected = (json.dumps(compile_policy(ROOT), ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if args.check:
        if not path.is_file() or path.read_text(encoding="utf-8").encode("utf-8") != expected:
            print(f"Drift: {DESTINATION.as_posix()}")
            return 1
        print(f"{DESTINATION.as_posix()}: 0 drift")
    else:
        path.write_bytes(expected)
        print(f"Generated {DESTINATION.as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
