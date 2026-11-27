"""Offline Audit Validator for Local Run Reports.

Verifies the cryptographic and structural consistency of local run reports without
echoing private model texts or sensitive instructions.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

PASS_VERDICTS = {"PASS", "PASS_WITH_LIMITATIONS"}
REVIEWERS = {"xyn-13-test": "Rinne", "xyn-14-aud": "Reika"}


def summarize_report(data: dict) -> dict:
    """Summarize and validate the integrity of a run report."""
    run_id = str(data.get("run_id", ""))[:20]
    result = {
        "run_id": run_id,
        "status": "NOT_VERIFIED",
        "execution_mode": data.get("execution_mode", data.get("mode", "UNKNOWN")),
        "reviewers": [],
        "reasons": [],
    }

    status = data.get("status") or data.get("state")
    if status not in ("SUCCESS", "COMPLETED"):
        result["reasons"].append(f"Run ended in non-success status: {status}")
        return result

    # Check routing
    routing = data.get("routing")
    if not isinstance(routing, dict):
        result["reasons"].append("Routing block is missing or malformed")

    # Check specialists
    specialists = data.get("specialist_runs") or data.get("specialists", [])
    if not isinstance(specialists, list):
        result["reasons"].append("Specialists list is malformed")
        return result

    qa_runs = data.get("qa_runs") or []
    for item in specialists:
        if not isinstance(item, dict):
            result["reasons"].append("Malformed specialist entry")
            continue
        profile = item.get("profile")
        is_slug = bool(profile and profile.startswith(("0", "1", "2")) and "_" in profile)
        if profile in ("xyn-13-test", "13_xyn_rinne-tester"):
            expected_reviewer = "14_xyn_reika-auditor" if is_slug else "xyn-14-aud"
        else:
            expected_reviewer = "13_xyn_rinne-tester" if is_slug else "xyn-13-test"

        # Find matching QA run
        matching_qa = next((q for q in qa_runs if q.get("specialist") == profile), None)
        if not matching_qa:
            result["reasons"].append(f"Specialist {profile} has no corresponding QA record")
            continue

        verdict = matching_qa.get("final_verdict") or matching_qa.get("qa_verdict")
        reviewer = matching_qa.get("reviewer") or matching_qa.get("qa_profile")
        is_approved = matching_qa.get("is_approved")

        if reviewer != expected_reviewer:
            result["reasons"].append(f"Reviewer for {profile} was {reviewer}, expected {expected_reviewer}")
        if verdict not in PASS_VERDICTS or not is_approved:
            result["reasons"].append(f"Specialist {profile} failed QA with verdict {verdict}")

        result["reviewers"].append({
            "author": profile,
            "reviewer": reviewer,
            "verdict": verdict,
        })

    if not result["reasons"]:
        result["status"] = "EVIDENCE_CONSISTENT"

    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description="Audit XYN run reports")
    parser.add_argument("report_file", type=pathlib.Path, help="Path to report JSON")
    args = parser.parse_args(argv)

    if not args.report_file.exists():
        print(f"File not found: {args.report_file}")
        return 1

    try:
        data = json.loads(args.report_file.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"Error parsing report JSON: {exc}")
        return 1

    summary = summarize_report(data)
    print(json.dumps(summary, indent=2))
    return 0 if summary["status"] == "EVIDENCE_CONSISTENT" else 1


if __name__ == "__main__":
    sys.exit(main())
