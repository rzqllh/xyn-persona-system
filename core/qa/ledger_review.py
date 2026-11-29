"""Run the governance checkpoint chain with independently observed evidence."""
from __future__ import annotations

import json
from subprocess import SubprocessError
from typing import Callable

from ..evidence.ledger import digest_of
from ..governance.engine import BOUNCE, CATALOG, GovernanceEngine, GovernanceError, parse_review_verdict
from ..routing.roster import normalize_profile_id
from .verifier import build_revision_prompt

RunnerCall = Callable[[str, str], tuple[int, str, str]]


def _prompt(task: str, deliverable: str, evidence_id: str, checker: str) -> str:
    canonical = checker[:6].upper()
    authority = next((kind for kind in ("hard_veto", "domain_block") if canonical in CATALOG[kind]), "")
    declaration = (
        f" If you must block under your assigned scope ({CATALOG[authority][canonical]}), "
        f"return {authority.upper()} as the verdict with a specific rationale."
        if authority else ""
    )
    return (
        "You are conducting an independent governance checkpoint. Evaluate the supplied evidence "
        "for correctness, scope, provenance, and test limitations. Make no changes to the workspace. "
        "Do not imply that the deliverable transcript is proof that tools or tests ran. "
        "Return a JSON object with verdict PASS, FAIL, NOT_TESTED or BLOCKED; a substantive rationale; "
        f"and evidence_ids naming the ledger evidence actually used.{declaration}\n"
        f"Ledger evidence_id: {evidence_id}\n\nTask: {task}\n\nDeliverable:\n{deliverable}"
    )


def review_artifact(
    engine: GovernanceEngine, run_id: str, *, artifact_id: str, makers: tuple[str, ...],
    task: str, deliverable: str, runner: RunnerCall, snapshot: Callable[[], str],
    allow_revision: bool = False, release: bool = False, refresh: Callable[[str], str] | None = None,
) -> dict:
    def fingerprint(content: str) -> str:
        return digest_of({"deliverable": content, "workspace": snapshot()})

    source = deliverable
    deliverable = refresh(source) if refresh else source
    engine.bind_artifact(run_id, artifact_id=artifact_id, makers=makers, fingerprint=fingerprint(deliverable))
    trace = {
        "specialist": makers[0], "reviewer": None, "final_verdict": "BLOCKED",
        "is_approved": False, "history": [], "final_deliverable": deliverable,
        "revision_done": False, "clarification_done": False,
    }

    def log_version() -> str:
        return engine.log_evidence(
            run_id, command="Observed specialist deliverable", exit_code=0, actor=makers[0],
            summary=f"Delivered artifact revision sha256={fingerprint(deliverable)}", artifact_id=artifact_id,
        )["evidence_id"]

    evidence_id = log_version()
    while checker := engine.next_checker(run_id, artifact_id):
        trace["reviewer"] = checker
        if release and checker == normalize_profile_id(CATALOG["stage_roles"]["3"][0]):
            if not _release_certificates(engine, run_id, runner, task, deliverable, snapshot):
                trace.update(error="Required release certificates were not verified.")
                return trace
        prompt = _prompt(task, deliverable, evidence_id, checker)
        for attempt in range(2):
            code, output, _ = runner(checker, prompt)
            try:
                current = refresh(source) if refresh else deliverable
            except (OSError, SubprocessError):
                # An unreadable rendering still invalidates the checker if its mutation can be observed.
                try:
                    revised_fingerprint = fingerprint(deliverable)
                except (OSError, SubprocessError):
                    pass
                else:
                    engine.observe_artifact(
                        run_id, artifact_id=artifact_id, checker=checker, fingerprint=revised_fingerprint,
                    )
                raise
            if engine.observe_artifact(
                run_id, artifact_id=artifact_id, checker=checker, fingerprint=fingerprint(current),
            ):
                trace["history"].append({"reviewer": checker, "outcome": "CHECKER_BECAME_MAKER"})
                if refresh and current == deliverable:
                    trace.update(error="Revised workspace bytes could not be reconstructed for the replacement checker.")
                    return trace
                deliverable = current
                trace["final_deliverable"] = current
                evidence_id = log_version()
                break
            verdict = parse_review_verdict(output if code == 0 else "")
            token = verdict.get("verdict")
            rationale = verdict.get("rationale")
            if token in ("HARD_VETO", "DOMAIN_BLOCK"):
                if checker[:6].upper() not in CATALOG[token.lower()] or not isinstance(rationale, str):
                    trace.update(error="The declared block lacks assigned authority or a reason.")
                else:
                    block = engine.block(run_id, actor=checker, reason=rationale.strip()[:240])
                    trace.update(final_verdict=token, error=rationale, block_id=block["block_id"])
                return trace
            result = engine.check_verdict(run_id, {**verdict, "artifact_id": artifact_id, "checker": checker})
            trace["history"].append({"reviewer": checker, "output": output, **result})
            if result["accepted"]:
                break
            if result["verdict"] == "MALFORMED" and code == 0 and not attempt:
                trace["clarification_done"] = True
                prompt += "\nThe prior response was malformed. Return exactly the requested JSON object."
                continue
            if allow_revision and not trace["revision_done"] and result["verdict"] in {"FAIL", "NOT_TESTED"}:
                trace["revision_done"] = True
                revision = build_revision_prompt(task, deliverable, output)
                revision_code, revision_output, _ = runner(makers[0], revision)
                if revision_code == 0 and revision_output.strip():
                    source = revision_output
                    deliverable = refresh(source) if refresh else source
                    trace["final_deliverable"] = deliverable
                    engine.revise_artifact(run_id, artifact_id=artifact_id, maker=makers[0], fingerprint=fingerprint(deliverable))
                    evidence_id = log_version()
                    break
            trace.update(final_verdict=result["verdict"], error=result["reason"])
            return trace

    trace.update(final_verdict="PASS", is_approved=True)
    return trace


def review_admissions(
    engine: GovernanceEngine, run_id: str, *, runner: RunnerCall,
    task: str, artifacts: list[dict], snapshot: Callable[[], str],
) -> None:
    evidence_id = engine.log_evidence(
        run_id, command="Core checkpoint ledger inspection", exit_code=0,
        summary=f"Observed artifact checkpoint report sha256={digest_of(artifacts)}",
    )["evidence_id"]
    original = snapshot()
    for persona, scope in CATALOG["admission_checkers"].items():
        prompt = (
            f"Decide the administrative admission checkpoint {scope}. Make no workspace edits. "
            f"Return JSON with verdict PASS or BOUNCE, a rationale, and evidence_ids. Reference the supplied "
            f"ledger evidence only if you verified it. Ledger evidence_id: {evidence_id}\n"
            f"Task: {task}\nObserved checkpoint summary: {json.dumps(artifacts, ensure_ascii=False)}"
        )
        code, output, _ = runner(normalize_profile_id(persona), prompt)
        decision = parse_review_verdict(output if code == 0 else "")
        rationale = decision.get("rationale", "")
        references = decision.get("evidence_ids", [decision.get("evidence_id")])
        token = BOUNCE
        if (
            decision.get("verdict") == "PASS" and isinstance(references, list) and references == [evidence_id]
            and isinstance(rationale, str) and rationale.strip() and original == snapshot()
        ):
            token = "PASS"
        engine.record_admission(
            run_id, actor=persona, verdict=token, evidence_id=evidence_id if token == "PASS" else "",
            reason=(rationale[:240] if isinstance(rationale, str) else "").strip() or "Admission evidence incomplete.",
        )


def _release_certificates(
    engine: GovernanceEngine, run_id: str, runner: RunnerCall, task: str, deliverable: str,
    snapshot: Callable[[], str],
) -> bool:
    baseline = snapshot()
    for persona, token in CATALOG["release_tokens"].items():
        evidence_id = engine.log_evidence(
            run_id, command="Observed release package", exit_code=0,
            summary=f"Release package review source sha256={digest_of(deliverable)}",
        )["evidence_id"]
        prompt = (
            f"Issue {token} only if the evidence establishes the required release criterion. "
            "Make no workspace edits. Return JSON with verdict, token, evidence_ids and rationale. "
            f"Ledger evidence_id: {evidence_id}\nTask: {task}\nRelease package: {deliverable}"
        )
        code, output, _ = runner(normalize_profile_id(persona), prompt)
        decision = parse_review_verdict(output if code == 0 else "")
        if (
            baseline != snapshot() or decision.get("verdict") != "PASS" or decision.get("token") != token
            or decision.get("evidence_ids") != [evidence_id]
        ):
            return False
        engine.certify_release_token(run_id, actor=persona, token=token, evidence_id=evidence_id)
    return True
