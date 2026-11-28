"""Independent QA Review Coordinator and Bounded Recovery Engine."""
from __future__ import annotations

from typing import Any, Callable, Dict, Optional, Tuple

from ..routing.roster import normalize_profile_id
from .maker_checker import MakerCheckerRegistry, MakerCheckerViolation
from .verdict import QAResponse, Verdict, explicit_qa_verdict, qa_has_reasoning


def build_qa_prompt(task: str, specialist: str, specialist_output: str) -> str:
    """Build the evaluation prompt for the independent QA reviewer (Rinne/Reika)."""
    return (
        "You are conducting mandatory independent QA on a specialist deliverable.\n"
        "Evaluate whether the specialist answer directly addresses the task, rests on justified "
        "reasoning, accurately reports limitations, and does NOT claim unverified empirical facts.\n\n"
        f"Original Task: {task}\n\n"
        f"Specialist ({specialist}) Deliverable:\n{specialist_output}\n\n"
        "Instructions:\n"
        "1. Scrutinize the technical correctness, assumptions, and scope.\n"
        "2. If assumptions are hypothetical, verify that the specialist clearly acknowledges them.\n"
        "3. Provide your substantive critique and findings.\n"
        "4. End with an explicit verdict on its own line in this exact format:\n"
        "VERDICT: PASS\n"
        "   or: VERDICT: PASS_WITH_LIMITATIONS\n"
        "   or: VERDICT: FAIL\n"
        "   or: VERDICT: NOT_TESTED\n"
        "   or: VERDICT: BLOCKED\n"
    )


def build_qa_clarification_prompt(qa_prompt: str, malformed_output: str) -> str:
    """Build a clarification prompt for the same reviewer when verdict was missing or malformed."""
    return (
        f"{qa_prompt}\n\n"
        "--- CORRECTION NOTICE ---\n"
        "Your previous response did NOT contain a recognizable VERDICT line or lacked rationale.\n"
        "Please provide your critique and conclude with an explicit verdict line:\n"
        "VERDICT: PASS | PASS_WITH_LIMITATIONS | FAIL | NOT_TESTED | BLOCKED\n\n"
        f"Previous response snippet: {malformed_output[:300]}"
    )


def build_revision_prompt(task: str, specialist_output: str, reviewer_critique: str) -> str:
    """Build a prompt asking the original specialist to revise their draft based on reviewer critique."""
    return (
        "Your draft was evaluated by independent QA and returned a rejection / limitations.\n"
        "Produce ONE revised deliverable directly addressing the reviewer's critique.\n"
        "Do not repeat identical errors. Clearly state assumptions and limitations.\n\n"
        f"Task: {task}\n\n"
        f"Reviewer Critique:\n{reviewer_critique}\n\n"
        f"Previous Draft:\n{specialist_output}\n\n"
        "Provide your revised deliverable now."
    )


class QACoordinator:
    """Coordinates independent QA reviews, bounded clarifications, and bounded revisions."""

    def __init__(self, runner_call: Callable[[str, str], Tuple[int, str, str]]):
        """runner_call is a function taking (profile, prompt) and returning (exit_code, stdout, stderr)."""
        self._runner = runner_call

    def review_deliverable(
        self,
        task: str,
        specialist: str,
        deliverable: str,
        allow_revision: bool = True,
        *,
        contributors: tuple[str, ...] = (),
    ) -> Dict[str, Any]:
        """Execute independent QA review on specialist deliverable.
        
        Returns a trace dict containing:
        - reviewer
        - initial_review
        - clarification_attempted
        - revision_attempted
        - final_verdict
        - final_deliverable
        - is_approved
        """
        reviewer = MakerCheckerRegistry.assign_checker(specialist)
        authors = {normalize_profile_id(author) for author in (specialist, *contributors)}
        if normalize_profile_id(reviewer) in authors:
            reviewer = MakerCheckerRegistry.assign_checker(reviewer)
            if normalize_profile_id(reviewer) in authors:
                raise MakerCheckerViolation("Both configured reviewers participated in the deliverable.")
        trace: Dict[str, Any] = {
            "specialist": specialist,
            "reviewer": reviewer,
            "initial_verdict": None,
            "clarification_done": False,
            "revision_done": False,
            "final_verdict": None,
            "final_deliverable": deliverable,
            "is_approved": False,
            "history": [],
        }

        # Step 1: Initial QA review
        prompt = build_qa_prompt(task, specialist, deliverable)
        code, out, err = self._runner(reviewer, prompt)
        qa_res = QAResponse.from_text(out if code == 0 else "", reviewer)
        trace["history"].append({"step": "initial_review", "code": code, "output": out, "verdict": qa_res.verdict})

        # Step 2: Bounded clarification if verdict missing or malformed
        if not qa_res.verdict or not qa_res.has_reasoning:
            trace["clarification_done"] = True
            clarify_prompt = build_qa_clarification_prompt(prompt, out)
            code, out, err = self._runner(reviewer, clarify_prompt)
            qa_res = QAResponse.from_text(out if code == 0 else "", reviewer)
            trace["history"].append({"step": "clarification", "code": code, "output": out, "verdict": qa_res.verdict})

        trace["initial_verdict"] = qa_res.verdict.value if qa_res.verdict else "MALFORMED"

        # Step 3: Bounded revision if substantive FAIL or NOT_TESTED with rationale
        if (
            allow_revision
            and qa_res.verdict in (Verdict.FAIL, Verdict.NOT_TESTED)
            and qa_res.has_reasoning
        ):
            trace["revision_done"] = True
            rev_prompt = build_revision_prompt(task, deliverable, qa_res.raw_text)
            rev_code, rev_out, rev_err = self._runner(specialist, rev_prompt)
            trace["history"].append({"step": "specialist_revision", "code": rev_code, "output": rev_out})

            if rev_code == 0 and rev_out.strip():
                trace["final_deliverable"] = rev_out
                # Independent re-review of the revised deliverable by the SAME reviewer
                re_review_prompt = build_qa_prompt(task, specialist, rev_out)
                r_code, r_out, r_err = self._runner(reviewer, re_review_prompt)
                qa_res = QAResponse.from_text(r_out if r_code == 0 else "", reviewer)
                trace["history"].append({"step": "re_review", "code": r_code, "output": r_out, "verdict": qa_res.verdict})

        # Final decision
        trace["final_verdict"] = qa_res.verdict.value if qa_res.verdict else "MALFORMED"
        trace["is_approved"] = qa_res.is_passing
        return trace
