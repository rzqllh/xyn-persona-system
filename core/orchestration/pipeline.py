"""End-to-End Multi-Agent Orchestration Pipeline.

Coordinates Ritsuka routing, parallel specialist dispatch, serialized independent QA,
bounded revision/clarification recovery, overclaim prevention, and evidence generation.
"""
from __future__ import annotations

import concurrent.futures
import re
from typing import Any, Dict, List, Optional, Tuple

from ..evidence.overclaim import enforce_evidence_boundaries
from ..evidence.report import create_run_report, save_run_report
from ..governance.policy import ExecutionMode, SIDE_EFFECT_KINDS
from ..qa.verifier import QACoordinator
from ..routing.roster import CONTROLLER, RITSUKA_CONTEXT, ROSTER
from ..routing.router import (
    RoutingError,
    build_routing_prompt,
    build_routing_repair_prompt,
    extract_json_block,
    validate_routing_plan,
)
from .runner import Runner, classify_failure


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
    role_desc = ROSTER.get(specialist, "Specialist")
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
    ):
        self.runner = runner
        self.runs_dir = runs_dir
        self.approval_store = approval_store

    def run(
        self,
        task: str,
        execution_mode: str = ExecutionMode.DIRECT_PROFILE.value,
        approval_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Execute the full multi-agent pipeline."""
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
        routing_prompt = build_routing_prompt(task)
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
                routing={"lead": None, "support": [], "reasoning": reasoning},
                specialist_runs=[],
                qa_runs=[],
                synthesis=c_out,
                status="SUCCESS" if c_code == 0 else "FAILED",
                error=classify_failure(c_code, c_out, c_err) if c_code != 0 else None,
            )
            save_run_report(report, self.runs_dir)
            return report

        # Case B: Specialist dispatch
        dispatch_group = [lead] + support
        specialist_runs: List[Dict[str, Any]] = []

        def run_spec(profile: str) -> Dict[str, Any]:
            prompt = build_specialist_prompt(task, profile)
            sc, so, se = self.runner.run(profile, prompt, timeout=120)
            return {
                "profile": profile,
                "exit_code": sc,
                "output": so,
                "error": se,
                "failure_kind": classify_failure(sc, so, se) if sc != 0 else "SUCCESS",
            }

        # Dispatch specialists in parallel (max 3 concurrent)
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(3, len(dispatch_group))) as pool:
            futures = [pool.submit(run_spec, p) for p in dispatch_group]
            for f in concurrent.futures.as_completed(futures):
                specialist_runs.append(f.result())

        # Check for specialist failures
        for s in specialist_runs:
            if s["exit_code"] != 0:
                report = create_run_report(
                    task=task,
                    controller=CONTROLLER,
                    execution_mode=execution_mode,
                    routing={"lead": lead, "support": support, "reasoning": reasoning},
                    specialist_runs=specialist_runs,
                    qa_runs=[],
                    synthesis=f"Eksekusi specialist {s['profile']} gagal ({s['failure_kind']}).",
                    status="FAILED",
                    error=s["failure_kind"],
                )
                save_run_report(report, self.runs_dir)
                return report

        # 3. Independent QA Phase (serialized execution)
        qa_coordinator = QACoordinator(lambda prof, p: self.runner.run(prof, p, timeout=120))
        qa_runs: List[Dict[str, Any]] = []
        all_passed = True

        for s in specialist_runs:
            qa_trace = qa_coordinator.review_deliverable(
                task=task,
                specialist=s["profile"],
                deliverable=s["output"],
                allow_revision=True,
            )
            qa_runs.append(qa_trace)
            if not qa_trace["is_approved"]:
                all_passed = False

        if not all_passed:
            # Rejection or unresolvable failure
            rejection_notes = [
                f"{q['reviewer']} rejected {q['specialist']}: {q['final_verdict']}"
                for q in qa_runs
                if not q["is_approved"]
            ]
            report = create_run_report(
                task=task,
                controller=CONTROLLER,
                execution_mode=execution_mode,
                routing={"lead": lead, "support": support, "reasoning": reasoning},
                specialist_runs=specialist_runs,
                qa_runs=qa_runs,
                synthesis="Deliverable ditolak oleh QA independen: " + "; ".join(rejection_notes),
                status="NOT_TESTED",
                error="QA_REJECTED",
            )
            save_run_report(report, self.runs_dir)
            return report

        # 4. Final Synthesis by Ritsuka
        synth_prompt = build_synthesis_prompt(task, specialist_runs, qa_runs)
        sc, raw_synth, se = self.runner.run(None, synth_prompt, timeout=90)

        # 5. Overclaim detection & evidence boundary enforcement
        clean_synth, had_overclaim, warnings = enforce_evidence_boundaries(task, raw_synth)

        # 6. Append clean attribution credits
        spec_names = ", ".join(s["profile"].split("-")[1] for s in specialist_runs)
        reviewer_names = ", ".join(set(q["reviewer"].split("-")[1] for q in qa_runs))
        attribution = f"\n\n_(Alur: Ritsuka | Spesialis: {spec_names} | QA: {reviewer_names})_"
        final_answer = clean_synth + attribution

        report = create_run_report(
            task=task,
            controller=CONTROLLER,
            execution_mode=execution_mode,
            routing={"lead": lead, "support": support, "reasoning": reasoning},
            specialist_runs=specialist_runs,
            qa_runs=qa_runs,
            synthesis=final_answer,
            status="SUCCESS",
        )
        save_run_report(report, self.runs_dir)
        return report
