"""End-to-End Multi-Agent Orchestration Pipeline.

Coordinates Ritsuka routing, bounded specialist dispatch, serialized independent QA,
bounded revision/clarification recovery, overclaim prevention, and evidence generation.
"""
from __future__ import annotations

import json
import re
import sqlite3
import subprocess
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from ..evidence.ledger import Ledger
from ..evidence.overclaim import enforce_evidence_boundaries
from ..evidence.report import create_run_report, get_default_runs_dir, save_run_report
from ..governance.engine import BOUNCE, STAGE4_PASS, GovernanceEngine, GovernanceError
from ..governance.policy import ExecutionMode, SIDE_EFFECT_KINDS
from ..qa.maker_checker import MakerCheckerViolation
from ..qa.ledger_review import review_admissions, review_artifact
from ..routing.front_door import Invocation, Tier, parse_invocation, select_tier
from ..routing.roster import (
    CONTROLLER, HANDLE_TO_ID, ID_TO_HANDLE, QA_PRIMARY, RITSUKA_CONTEXT, ROSTER, normalize_profile_id,
)
from ..routing.router import (
    RoutingError,
    build_routing_prompt,
    build_routing_repair_prompt,
    extract_json_block,
    validate_routing_plan,
)
from .dispatch import DispatchWave
from .inspection import (
    MAX_REVIEW_BYTES,
    ReviewEvidenceError,
    artifact_fingerprint,
    current_diff,
    read_runs,
    untracked_text_evidence,
)
from .runner import Runner, classify_failure
from .watchdog import ChildWatchdog


SHARED_WORKSPACE_RULE = (
    "\nRitsuka serializes these assignments in the shared workspace. "
    "Keep edits within your assigned scope and return before any background write can continue.\n"
)


def detect_side_effects(task: str) -> List[str]:
    """Detect keywords indicating high-risk operations requiring explicit human approval."""
    task_lower = task.lower()
    found = []
    for kind in SIDE_EFFECT_KINDS:
        if re.search(r"\b" + re.escape(kind) + r"\b", task_lower):
            found.append(kind)
    return found


def build_specialist_prompt(task: str, specialist: str) -> str:
    """Build the task prompt for an assigned specialist."""
    role_desc = ROSTER.get(normalize_profile_id(specialist), "Specialist")
    return (
        f"You are {specialist} ({role_desc}).\n"
        "Execute your domain-specific analysis for the task below.\n"
        "Be concrete, evidence-grounded, and state your assumptions explicitly.\n"
        "Do NOT invent empirical findings or claim unverified external reports.\n\n"
        f"Task: {task}\n"
    )


def build_synthesis_prompt(
    task: str,
    specialist_results: List[Dict[str, Any]],
    qa_results: List[Dict[str, Any]],
) -> str:
    """Build the final synthesis prompt for Ritsuka."""
    specs_summary = []
    for s in specialist_results:
        specs_summary.append(f"### {s['profile']} Output:\n{s['output']}\n")

    qa_summary = []
    for q in qa_results:
        qa_summary.append(
            f"- Reviewer {q['reviewer']} on {q['specialist']}: {q['final_verdict']}\n"
        )

    return (
        f"{RITSUKA_CONTEXT}\n\n"
        "Synthesize the final answer for the user based strictly on the verified specialist work "
        "and QA findings below.\n"
        "Rules:\n"
        "1. Speak naturally in your authentic voice (calm, direct, Indonesian).\n"
        "2. Answer the user's question first.\n"
        "3. Do not claim unverified empirical facts or hide limitations.\n"
        "4. Do NOT output metadata like XYN_STATUS=... or raw internal traces.\n\n"
        f"User Task: {task}\n\n"
        "Verified Specialist Work:\n" + "\n".join(specs_summary) + "\n"
        "Independent QA Verdicts:\n" + "\n".join(qa_summary) + "\n"
        "Provide your final synthesized response now."
    )


class OrchestrationPipeline:
    """Main orchestration controller for multi-agent workflows."""

    def __init__(
        self,
        runner: Runner,
        runs_dir: Optional[Any] = None,
        approval_store: Optional[Any] = None,
        *,
        workspace: Path | None = None,
        announce: Callable[[str], None] = print,
        assistant_dispatch: Callable[[str, str], tuple[int, str, str]] | None = None,
        watchdog: ChildWatchdog | None = None,
    ):
        self.runner = runner
        self.runs_dir = runs_dir
        self.approval_store = approval_store
        self.workspace = Path(workspace) if workspace is not None else Path.cwd()
        self.announce = announce
        self.assistant_dispatch = assistant_dispatch
        self.watchdog = watchdog

    def run(
        self,
        task: str,
        execution_mode: str = ExecutionMode.DIRECT_PROFILE.value,
        approval_id: Optional[str] = None,
        *,
        review_makers: tuple[str, ...] = (),
    ) -> Dict[str, Any]:
        """Execute a task or a portable command through Ritsuka."""
        invocation = parse_invocation(task)
        if invocation:
            if invocation.kind == "status":
                runs_dir = Path(self.runs_dir) if self.runs_dir else Path(__file__).resolve().parents[2] / ".runs"
                child_runs = self.watchdog.status() if self.watchdog else []
                return {
                    "controller": "ritsuka",
                    "runs": read_runs(runs_dir),
                    "child_runs": child_runs,
                    "child_telemetry": "OBSERVED" if child_runs else "UNAVAILABLE",
                }
            if invocation.kind == "review":
                return self._review_diff(execution_mode, review_makers)
            task = invocation.task

        # 0. High-risk side-effect authorization gate (GOV-01)
        side_effects = detect_side_effects(task)
        if side_effects:
            is_approved = False
            if self.approval_store and approval_id:
                is_approved = self.approval_store.is_approved(approval_id)
            if not is_approved:
                report = create_run_report(
                    task=task,
                    controller=CONTROLLER,
                    execution_mode=execution_mode,
                    routing={"lead": None, "support": [], "reasoning": f"Blocked by governance: {side_effects} requires active approval"},
                    specialist_runs=[],
                    qa_runs=[],
                    synthesis=f"Operasi berisiko tinggi ({', '.join(side_effects)}) diblokir oleh governance gate karena belum disetujui (memerlukan persetujuan aktif di ApprovalStore).",
                    status="BLOCKED",
                    error="APPROVAL_REQUIRED",
                )
                save_run_report(report, self.runs_dir)
                return report

        # 1. Routing phase
        if invocation and invocation.forced_profile:
            plan = {
                "lead": invocation.forced_profile, "support": [],
                "reasoning": "Owner pinned the lead specialist through Ritsuka.",
            }
        else:
            routing_prompt = build_routing_prompt(task, portable=invocation is not None)
            code, out, err = self.runner.run(None, routing_prompt, timeout=60)
            plan = extract_json_block(out)
            if not plan:
                # Bounded retry: repair prompt
                repair_prompt = build_routing_repair_prompt(task, out)
                code, out, err = self.runner.run(None, repair_prompt, timeout=60)
                plan = extract_json_block(out)

        if not plan:
            report = create_run_report(
                task=task,
                controller=CONTROLLER,
                execution_mode=execution_mode,
                routing={"raw": out},
                specialist_runs=[],
                qa_runs=[],
                synthesis="Maaf, controller tidak dapat memproses format routing task ini.",
                status="FAILED",
                error=classify_failure(code, out, err),
            )
            save_run_report(report, self.runs_dir)
            return report

        try:
            lead, support, reasoning = validate_routing_plan(plan)
        except RoutingError as exc:
            report = create_run_report(
                task=task,
                controller=CONTROLLER,
                execution_mode=execution_mode,
                routing=plan,
                specialist_runs=[],
                qa_runs=[],
                synthesis=f"Routing error: {exc}",
                status="BLOCKED",
                error=str(exc),
            )
            save_run_report(report, self.runs_dir)
            return report

        if invocation:
            lead = normalize_profile_id(lead)
            support = [normalize_profile_id(profile) for profile in support]
        routing = {"lead": lead, "support": support, "reasoning": reasoning}
        tier = select_tier(invocation or Invocation("task", task), len(support)).value
        if side_effects:
            tier = Tier.RELEASE.value
        if lead:
            routing["tier"] = tier
            routing["tier_source"] = "owner" if invocation and invocation.tier_override else "auto"
            if invocation:
                self.announce(f"Ritsuka · {tier}")

        if not lead and (side_effects or tier == Tier.RELEASE.value):
            routing["tier"] = tier
            routing["governance"] = {"verdict": BOUNCE, "release_authorized": False}
            report = create_run_report(
                task=task, controller=CONTROLLER, execution_mode=execution_mode, routing=routing,
                specialist_runs=[], qa_runs=[], synthesis="Gerbang diblokir. Perlu build chain dan verifikasi.",
                status="BLOCKED", error="GOVERNANCE_CHAIN_REQUIRED",
            )
            save_run_report(report, self.runs_dir)
            return report

        # Case A: Casual conversation or direct controller answer
        if lead is None:
            direct_prompt = (
                f"{RITSUKA_CONTEXT}\n\n"
                f"User Task: {task}\n\n"
                "Answer directly and concisely in natural Indonesian."
            )
            c_code, c_out, c_err = self.runner.run(None, direct_prompt, timeout=60)
            report = create_run_report(
                task=task,
                controller=CONTROLLER,
                execution_mode=execution_mode,
                routing=routing,
                specialist_runs=[],
                qa_runs=[],
                synthesis=c_out,
                status="SUCCESS" if c_code == 0 else "FAILED",
                error=classify_failure(c_code, c_out, c_err) if c_code != 0 else None,
            )
            save_run_report(report, self.runs_dir)
            return report

        # Case B: Prepare evidence through a specialist. Stage 5/6 execution is separate.
        dispatch_task = f"Prepare the request for independent checks. Do not execute it: {task}" if side_effects else task
        dispatch_group = [lead] + support
        specialist_runs: List[Dict[str, Any]] = []
        wave = DispatchWave(lead, support) if invocation else None
        if invocation:
            routing["assistant_dispatch"] = "AVAILABLE" if self.assistant_dispatch else "UNAVAILABLE"
            routing["dispatch"] = "SERIAL_SHARED_WORKSPACE"

        def run_spec(profile: str) -> Dict[str, Any]:
            try:
                return run_spec_within_wave(profile)
            finally:
                if wave:
                    wave.complete_specialist(profile)

        def run_spec_within_wave(profile: str) -> Dict[str, Any]:
            prompt = build_specialist_prompt(dispatch_task, profile) + SHARED_WORKSPACE_RULE
            if wave:
                if self.assistant_dispatch:
                    prompt += (
                        '\nTo request one optional assistant through Ritsuka, return only '
                        '{"assistant":"first-name","task":"bounded work"} before producing your deliverable. '
                        'Wait for Ritsuka to decide and relay the result. Do not invoke a child yourself.\n'
                    )
            sc, so, se = self.runner.run(profile, prompt, timeout=120)
            assistant = None
            if wave and sc == 0:
                request = self._assistant_request(so)
                if request:
                    sc, so, se, assistant = self._run_assistant(wave, profile, dispatch_task, request)
            result = {
                "profile": profile,
                "exit_code": sc,
                "output": so,
                "error": se,
                "failure_kind": classify_failure(sc, so, se) if sc != 0 else "SUCCESS",
            }
            if assistant:
                result["assistant"] = assistant
            return result

        specialist_runs = [run_spec(profile) for profile in dispatch_group]

        # Check for specialist failures
        for s in specialist_runs:
            if s["exit_code"] != 0:
                report = create_run_report(
                    task=task,
                    controller=CONTROLLER,
                    execution_mode=execution_mode,
                    routing=routing,
                    specialist_runs=specialist_runs,
                    qa_runs=[],
                    synthesis=f"Eksekusi specialist {s['profile']} gagal ({s['failure_kind']}).",
                    status="FAILED",
                    error=s["failure_kind"],
                )
                save_run_report(report, self.runs_dir)
                return report

        # Review the combined workspace package, with every participating maker in provenance.
        contributors = []
        for specialist in specialist_runs:
            contributors.append(specialist["profile"])
            assistant = specialist.get("assistant", {})
            if "exit_code" in assistant:
                contributors.append(assistant["profile"])
        bundle = "\n\n".join(
            f"### {self._handle(specialist['profile'])}\n{specialist['output']}"
            for specialist in specialist_runs
        )
        trace, governance = self._governed_review(
            tier, task, bundle, tuple(contributors), artifact_id="workspace-package",
            allow_revision=len(specialist_runs) == 1 and not side_effects,
        )
        routing["governance"] = governance
        qa_runs = [trace]
        if governance["verdict"] != STAGE4_PASS:
            report = create_run_report(
                task=task, controller=CONTROLLER, execution_mode=execution_mode, routing=routing,
                specialist_runs=specialist_runs, qa_runs=qa_runs,
                synthesis="Deliverable dikembalikan oleh gate independen. " + trace.get("error", "Admission belum lengkap."),
                status="NOT_TESTED", error="QA_REJECTED",
            )
            save_run_report(report, self.runs_dir)
            return report

        if trace.get("revision_done") and len(specialist_runs) == 1:
            specialist_runs[0]["output"] = trace["final_deliverable"]
        # 4. Final Synthesis by Ritsuka
        synth_prompt = build_synthesis_prompt(task, specialist_runs, qa_runs)
        sc, raw_synth, se = self.runner.run(
            None, synth_prompt + "\nDo not modify the reviewed workspace.", timeout=90,
        )
        snapshot_error = None
        try:
            if artifact_fingerprint(self.workspace) != governance["workspace_fingerprint"]:
                snapshot_error = "Workspace changed after the final gate."
        except (OSError, subprocess.SubprocessError):
            snapshot_error = "Workspace fingerprint unavailable after synthesis."
        if snapshot_error:
            ledger = Ledger(self._governance_db())
            try:
                GovernanceEngine(ledger).invalidate_run(governance["run_id"], reason=snapshot_error)
            finally:
                ledger.close()
            governance.update(verdict=BOUNCE, reason=snapshot_error)

        # 5. Overclaim detection & evidence boundary enforcement
        clean_synth, had_overclaim, _ = enforce_evidence_boundaries(task, raw_synth)
        if sc or had_overclaim or snapshot_error:
            status = "FAILED" if sc else "NOT_TESTED"
            error = classify_failure(sc, raw_synth, se) if sc else "SYNTHESIS_EVIDENCE_BOUNDARY"
            if snapshot_error:
                error = "SYNTHESIS_ARTIFACT_CHANGED"
            report = create_run_report(
                task=task, controller=CONTROLLER, execution_mode=execution_mode, routing=routing,
                specialist_runs=specialist_runs, qa_runs=qa_runs, status=status, error=error,
                synthesis="Paket sudah diperiksa, tetapi Ritsuka belum bisa menerbitkan sintesis yang terverifikasi.",
            )
            save_run_report(report, self.runs_dir)
            return report

        # 6. Append clean attribution credits
        spec_names = ", ".join(self._handle(s["profile"]) for s in specialist_runs)
        reviewer_names = ", ".join(dict.fromkeys(
            self._handle(check["reviewer"]) for check in trace["history"] if check.get("accepted")
        ))
        attribution = f"\n\n_(Alur: Ritsuka | Spesialis: {spec_names} | QA: {reviewer_names})_"
        final_answer = clean_synth + attribution

        report = create_run_report(
            task=task,
            controller=CONTROLLER,
            execution_mode=execution_mode,
            routing=routing,
            specialist_runs=specialist_runs,
            qa_runs=qa_runs,
            synthesis=final_answer,
            status="SUCCESS",
        )
        save_run_report(report, self.runs_dir)
        return report

    def _governance_db(self) -> Path:
        base = Path(self.runs_dir) if self.runs_dir is not None else get_default_runs_dir()
        return base / "governance.db"

    def _governed_review(
        self, tier: str, task: str, deliverable: str, makers: tuple[str, ...], *,
        artifact_id: str, allow_revision: bool = False, tracked_only: bool = False,
    ) -> tuple[dict, dict]:
        ledger = None
        run_id = None
        try:
            ledger = Ledger(self._governance_db())
            engine = GovernanceEngine(ledger)
            run_id = engine.route(tier, task)["run_id"]

            def run(profile: str, prompt: str) -> tuple[int, str, str]:
                return self.runner.run(profile, prompt, timeout=120)

            def snapshot() -> str:
                return artifact_fingerprint(self.workspace, tracked_only=tracked_only)

            def refresh(source: str) -> str:
                diff = current_diff(self.workspace)
                if tracked_only:
                    return diff
                untracked = untracked_text_evidence(
                    self.workspace, byte_budget=MAX_REVIEW_BYTES - len(diff.encode("utf-8")),
                )
                return (
                    f"{source}\n\nCurrent tracked workspace diff:\n{diff}"
                    f"\n\nCurrent untracked text artifacts (JSON path and content):\n{json.dumps(untracked)}"
                )

            trace = review_artifact(
                engine, run_id, artifact_id=artifact_id, makers=makers, task=task,
                deliverable=deliverable, runner=run, snapshot=snapshot,
                allow_revision=allow_revision, release=tier == Tier.RELEASE.value,
                refresh=refresh,
            )
            if trace["is_approved"]:
                review_admissions(engine, run_id, runner=run, task=task, artifacts=[trace], snapshot=snapshot)
            return trace, {"run_id": run_id, "workspace_fingerprint": snapshot(), **engine.finalize(run_id)}
        except (GovernanceError, OSError, sqlite3.Error, subprocess.SubprocessError) as exc:
            if run_id is not None and isinstance(exc, ReviewEvidenceError):
                engine.invalidate_run(run_id, reason=str(exc))
            return (
                {"reviewer": None, "final_verdict": "BLOCKED", "is_approved": False, "error": str(exc)},
                {"run_id": run_id, "verdict": BOUNCE, "release_authorized": False},
            )
        finally:
            if ledger is not None:
                ledger.close()

    @staticmethod
    def _handle(profile: str) -> str:
        return ID_TO_HANDLE[normalize_profile_id(profile)]

    @staticmethod
    def _assistant_request(output: str) -> dict | None:
        try:
            request = json.loads(output)
        except ValueError:
            return None
        if isinstance(request, dict) and set(request) == {"assistant", "task"}:
            return request
        return None

    def _run_assistant(
        self, wave: DispatchWave, parent: str, task: str, request: dict,
    ) -> tuple[int, str, str, dict]:
        requested_handle = request["assistant"]
        helper = HANDLE_TO_ID.get(requested_handle.lower()) if isinstance(requested_handle, str) else None
        child_task = request["task"]
        trace = {"profile": helper, "parent": parent, "depth": 2}
        try:
            if not helper or not isinstance(child_task, str) or not child_task.strip():
                raise ValueError("Assistant requests require a known first name and a bounded task.")
            if self.assistant_dispatch is None:
                raise ValueError("This host has no bounded assistant dispatcher.")
            if detect_side_effects(child_task):
                raise ValueError("Assistant requests cannot initiate an approval-gated operation.")
            wave.claim_assistant(parent, helper)
        except ValueError as exc:
            trace.update(status="DENIED", reason=str(exc))
            relay = "Ritsuka declined the assistant request. Complete the task yourself."
        else:
            try:
                prompt = build_specialist_prompt(child_task, helper) + SHARED_WORKSPACE_RULE + (
                    "\nYou are the depth-two assistant. Report evidence to Ritsuka. "
                    "Do not delegate or act as checker on the assisted work."
                )
                code, output, error = self.assistant_dispatch(helper, prompt)
            except Exception as exc:
                code, output, error = 1, "", f"Assistant dispatcher error: {exc}"
            finally:
                wave.release_assistant(parent)
            trace.update(
                status="COMPLETED" if code == 0 else "ERROR", exit_code=code,
                output=output, error=error,
            )
            relay = (
                f"Assistant evidence from {self._handle(helper)}:\n{output}"
                if code == 0 else "Assistant execution failed. Complete the task yourself."
            )
        prompt = build_specialist_prompt(task, parent) + SHARED_WORKSPACE_RULE + (
            f"\n{relay}\nReturn your deliverable to Ritsuka. Do not request another assistant."
        )
        code, output, error = self.runner.run(parent, prompt, timeout=120)
        if code == 0 and self._assistant_request(output) is not None:
            return 1, "", "A specialist submitted a second assistant request.", trace
        return code, output, error, trace

    def _review_diff(
        self, execution_mode: str, makers: tuple[str, ...],
    ) -> Dict[str, Any]:
        tier = select_tier(Invocation("review", "")).value
        qa_runs = []
        error = None
        governance = {"verdict": BOUNCE, "release_authorized": False}
        try:
            if any(normalize_profile_id(maker) is None for maker in makers):
                raise MakerCheckerViolation("Review maker provenance contains an unknown profile.")
            diff = current_diff(self.workspace)
            if not diff:
                synthesis = "Diff Git terlacak kosong. Belum ada artefak untuk diperiksa."
                status = "NOT_TESTED"
                error = "EMPTY_DIFF"
            elif not makers:
                self.announce(f"Ritsuka · {tier}")
                prompt = (
                    "Find defects or regressions in the supplied tracked Git diff. "
                    "Use only this evidence and make no edits. Report advisory findings without "
                    "a verdict because maker provenance is unavailable.\n\n"
                    f"{diff}"
                )
                code, output, failure = self.runner.run(QA_PRIMARY, prompt, timeout=120)
                findings = re.sub(r"(?im)^\s*VERDICT\s*:.*$", "", output).strip() if code == 0 else ""
                qa_runs.append({
                    "reviewer": None, "prepared_by": QA_PRIMARY, "final_verdict": "NOT_TESTED",
                    "is_approved": False, "advisory_findings": findings,
                    "error": classify_failure(code, output, failure) if code else None,
                })
                synthesis = "Verifikasi independen menunggu identitas semua pembuat perubahan."
                status = "NEEDS_HUMAN"
                error = "REVIEW_MAKER_PROVENANCE_REQUIRED"
            else:
                self.announce(f"Ritsuka · {tier}")
                trace, governance = self._governed_review(
                    tier, "Review the tracked workspace diff for defects and regressions.",
                    diff, makers, artifact_id="tracked-diff", tracked_only=True,
                )
                qa_runs.append(trace)
                status = "SUCCESS" if governance["verdict"] == STAGE4_PASS else "NOT_TESTED"
                synthesis = (
                    f"Review diff Git menghasilkan {trace['final_verdict']}."
                    f" Gerbang admission menghasilkan {governance['verdict']}."
                )
                if status != "SUCCESS":
                    error = "QA_REJECTED"
        except (OSError, subprocess.SubprocessError, MakerCheckerViolation) as exc:
            synthesis = f"Review diblokir. {exc}"
            status = "BLOCKED"
            error = "REVIEW_UNAVAILABLE"
        synthesis += " Cakupan review adalah perubahan Git terlacak. File untracked dan jalur terlindungi di luar cakupan."
        report = create_run_report(
            task="xyn review", controller=CONTROLLER, execution_mode=execution_mode,
            routing={"lead": None, "support": [], "tier": tier, "governance": governance},
            specialist_runs=[], qa_runs=qa_runs, synthesis=synthesis,
            status=status, error=error,
        )
        save_run_report(report, self.runs_dir)
        return report
