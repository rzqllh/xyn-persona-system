"""Ledger-backed governance for the controller, bridge, and portable CLI."""
from __future__ import annotations

import json
import re
import uuid
from pathlib import Path

from ..evidence.ledger import Ledger
from ..evidence.report import redact_confidential
from ..qa.verdict import Verdict, explicit_qa_verdict
from ..routing.roster import normalize_profile_id

CATALOG = json.loads(Path(__file__).with_name("governance.json").read_text(encoding="utf-8"))
STAGE4_PASS, BOUNCE, DECISION_REQUEST = CATALOG["stage4_tokens"]


class GovernanceError(ValueError):
    """Invalid governance input or an unavailable independent checkpoint."""


def _profile(value: str) -> str:
    profile = normalize_profile_id(value)
    if profile is None:
        raise GovernanceError(f"Unknown persona: {value!r}")
    return profile[:6].upper()


def _require_text(value: str, name: str, limit: int) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise GovernanceError(f"{name} must contain 1 to {limit} characters.")
    return value


def parse_review_verdict(text: str) -> dict:
    """Read a structured verdict. The legacy parser supplies diagnostics only."""
    fenced = re.search(r"(?ms)^\s*\x60{3}(?i:json)\s*\n(.+?)^\s*\x60{3}\s*$", text)
    try:
        parsed = json.loads(fenced[1] if fenced else text)
    except ValueError:
        parsed = None
    if isinstance(parsed, dict):
        return parsed
    return {"verdict": explicit_qa_verdict(text) or "MALFORMED", "evidence_ids": []}


def _select_checker(
    primary: str, makers: set[str], stages: list[int], completed: tuple[str, ...]
) -> str | None:
    if any(CATALOG["reviewers"][maker]["status"] == "PROVISIONAL" for maker in makers):
        raise GovernanceError("Reika's checker mapping is PROVISIONAL and requires the owner's decision.")
    required = [
        persona for stage in (2, 3) if stage in stages for persona in CATALOG["stage_roles"][str(stage)]
    ]
    step = len(completed)
    if step > len(required):
        return None

    if step:
        owner = required[step - 1]
        if owner in makers:
            raise GovernanceError(f"Mandatory stage checker {owner} is a participating maker.")
        return owner

    for checker in CATALOG["reviewers"][primary]["candidates"]:
        if checker not in makers:
            return checker
    raise GovernanceError(f"No eligible independent peer remains for {primary}.")


def reviewer_chain(makers: tuple[str, ...], tier: str) -> tuple[str, ...]:
    """Resolve reviewer order from the generated catalog."""
    if not makers or tier not in CATALOG["tiers"]:
        raise GovernanceError("A lead maker and known tier are required.")
    primary, *contributors = map(_profile, makers)
    completed: tuple[str, ...] = ()
    while checker := _select_checker(primary, {primary, *contributors}, CATALOG["tiers"][tier], completed):
        completed += (checker,)
    return tuple(normalize_profile_id(checker) for checker in completed)


def _artifact(events: list[dict], artifact_id: str) -> tuple[dict, int]:
    for position in range(len(events) - 1, -1, -1):
        event = events[position]
        if event["event"] in {"ARTIFACT_BOUND", "ARTIFACT_REVISED", "CHECKER_BECAME_MAKER"} and event["evidence_ref"] == artifact_id:
            return json.loads(event["detail"]), position
    raise GovernanceError(f"Artifact is not bound to this run: {artifact_id!r}.")


def _last_revision(events: list[dict]) -> int:
    return max(
        (i for i, event in enumerate(events)
         if event["event"] in {"ARTIFACT_BOUND", "ARTIFACT_REVISED", "CHECKER_BECAME_MAKER"}),
        default=-1,
    )


def _approved_checkers(events: list[dict], artifact_id: str, position: int) -> tuple[str, ...]:
    return tuple(
        event["actor"] for event in events[position + 1:]
        if event["event"] == "CHECKPOINT_PASSED" and event["evidence_ref"] == artifact_id
    )


def _evidence(events: list[dict], evidence_ids: list[str], artifact_id: str | None, after: int = -1) -> bool:
    if not evidence_ids:
        return False
    indexed = {
        event["evidence_ref"]: json.loads(event["detail"])
        for event in events[after + 1:] if event["event"] == "GOVERNANCE_EVIDENCE"
    }
    return (
        all(ref in indexed and (artifact_id is None or indexed[ref]["artifact_id"] == artifact_id) for ref in evidence_ids)
        and any(indexed[ref]["exit_code"] == 0 for ref in evidence_ids)
    )


def _active_blocks(events: list[dict]) -> dict[str, tuple[dict, int]]:
    active = {}
    for position, event in enumerate(events):
        if event["event"] in {"HARD_VETO", "DOMAIN_BLOCK"}:
            active[event["evidence_ref"]] = (event, position)
        if event["event"] == "BLOCK_RETRACTED":
            active.pop(event["evidence_ref"])
        if event["event"] == "DOMAIN_TIE_BREAK":
            for reference in json.loads(event["detail"])["blocks"]:
                active.pop(reference)
    return active


class GovernanceEngine:
    def __init__(self, ledger: Ledger):
        self.ledger = ledger

    def route(self, tier: str, task: str) -> dict:
        _require_text(task, "Task", 10000)
        if not isinstance(tier, str) or tier not in CATALOG["tiers"]:
            raise GovernanceError(f"Unknown tier: {tier!r}.")
        task_row = self.ledger.register_task(
            project_id=f"xyn-governance:{tier}", objective=redact_confidential(task), owner_role="XYN-01"
        )
        return {
            "run_id": task_row["task_id"], "tier": tier, "task": task,
            "stages": CATALOG["tiers"][tier], "build_chains": CATALOG["build_chains"],
        }

    def _stages(self, run_id: str) -> list[int]:
        task = self.ledger.get_task(run_id)
        prefix = "xyn-governance:"
        tier = task["project_id"].removeprefix(prefix) if task and task["project_id"].startswith(prefix) else None
        if tier not in CATALOG["tiers"]:
            raise GovernanceError(f"Unknown governance run: {run_id!r}.")
        return CATALOG["tiers"][tier]

    def bind_artifact(self, run_id: str, *, artifact_id: str, makers: tuple[str, ...], fingerprint: str) -> None:
        self._stages(run_id)
        _require_text(artifact_id, "Artifact ID", 128)
        _require_text(fingerprint, "Artifact fingerprint", 128)
        if not makers:
            raise GovernanceError("Artifact requires at least one maker.")
        known_makers = list(dict.fromkeys(map(_profile, makers)))

        def validate(events: list[dict]) -> None:
            if any(event["event"] == "ARTIFACT_BOUND" and event["evidence_ref"] == artifact_id for event in events):
                raise GovernanceError(f"Artifact is already bound: {artifact_id!r}.")

        self.ledger.record_event(
            run_id, known_makers[0], "ARTIFACT_BOUND",
            json.dumps({"makers": known_makers, "fingerprint": fingerprint}), artifact_id, validate=validate,
        )

    def log_evidence(
        self, run_id: str, *, command: str, exit_code: int, summary: str,
        artifact_id: str = "", actor: str = "XYN-01",
    ) -> dict:
        self._stages(run_id)
        _require_text(command, "Command", 180)
        _require_text(summary, "Summary", 280)
        if type(exit_code) is not int:
            raise GovernanceError("Exit code must be an integer.")
        reference = f"E-{uuid.uuid4().hex}"

        def validate(events: list[dict]) -> None:
            if artifact_id:
                _artifact(events, artifact_id)

        self.ledger.record_event(
            run_id, _profile(actor), "GOVERNANCE_EVIDENCE",
            json.dumps(redact_confidential({"command": command, "exit_code": exit_code, "summary": summary,
                                             "artifact_id": artifact_id}), ensure_ascii=False), reference, validate=validate,
        )
        return {"run_id": run_id, "evidence_id": reference}

    @staticmethod
    def _expected_checker(stages: list[int], events: list[dict], artifact_id: str) -> str | None:
        artifact, position = _artifact(events, artifact_id)
        return _select_checker(
            artifact["makers"][0], set(artifact["makers"]), stages,
            _approved_checkers(events, artifact_id, position),
        )

    def next_checker(self, run_id: str, artifact_id: str) -> str | None:
        next_id = self._expected_checker(self._stages(run_id), self.ledger.list_events(run_id), artifact_id)
        return normalize_profile_id(next_id) if next_id else None

    def observe_artifact(self, run_id: str, *, artifact_id: str, checker: str, fingerprint: str) -> bool:
        """Invalidate verdicts when the assigned checker changed the reviewed artifact."""
        stages = self._stages(run_id)
        assigned = _profile(checker)
        _require_text(fingerprint, "Artifact fingerprint", 128)

        def validate(events: list[dict]) -> None:
            artifact, _ = _artifact(events, artifact_id)
            if assigned != self._expected_checker(stages, events, artifact_id):
                raise GovernanceError("Artifact observation must come from the assigned checker.")
            if fingerprint == artifact["fingerprint"]:
                raise _Unchanged
            detail.update(makers=[*artifact["makers"], assigned])

        detail = {"fingerprint": fingerprint}
        try:
            # Render the detail after validation has identified the preceding makers.
            self.ledger.record_event(
                run_id, assigned, "CHECKER_BECAME_MAKER",
                lambda: json.dumps(detail), artifact_id, validate=validate,
            )
        except _Unchanged:
            return False
        return True

    def revise_artifact(self, run_id: str, *, artifact_id: str, maker: str, fingerprint: str) -> None:
        self._stages(run_id)
        author = _profile(maker)
        _require_text(fingerprint, "Artifact fingerprint", 128)
        detail = {"fingerprint": fingerprint}

        def validate(events: list[dict]) -> None:
            artifact, _ = _artifact(events, artifact_id)
            if author not in artifact["makers"]:
                raise GovernanceError("Only a participating maker may revise the artifact.")
            detail.update(makers=artifact["makers"])

        self.ledger.record_event(
            run_id, author, "ARTIFACT_REVISED", lambda: json.dumps(detail), artifact_id, validate=validate,
        )

    def check_verdict(self, run_id: str, verdict: dict) -> dict:
        stages = self._stages(run_id)
        if not isinstance(verdict, dict):
            raise GovernanceError("Verdict must be a JSON object.")
        token = verdict.get("verdict")
        result = {"accepted": False, "verdict": token if isinstance(token, str) else "MALFORMED",
                  "release_authorized": False}
        if token != Verdict.PASS.value:
            return {**result, "reason": "An exact PASS is required for a review checkpoint."}
        refs = verdict.get("evidence_ids", [verdict.get("evidence_id")])
        if (
            not isinstance(refs, list) or not 1 <= len(refs) <= 24
            or any(not isinstance(ref, str) or not 1 <= len(ref) <= 128 for ref in refs)
        ):
            return {**result, "reason": "PASS requires at least one existing evidence_id."}
        artifact_id = verdict.get("artifact_id", "")
        if not isinstance(artifact_id, str):
            return {**result, "reason": "Invalid artifact ID."}

        def validate(events: list[dict]) -> None:
            if _active_blocks(events) or any(event["event"] == "RUN_INVALIDATED" for event in events):
                raise GovernanceError("An unresolved block or invalidated run remains.")
            position = -1
            if artifact_id:
                _, position = _artifact(events, artifact_id)
                if _profile(verdict.get("checker")) != self._expected_checker(stages, events, artifact_id):
                    raise GovernanceError("Verdict must come from the current independent checker in chain order.")
                previous = _approved_checkers(events, artifact_id, position)
                if 3 in stages and len(previous) == 1 + len(CATALOG["stage_roles"]["2"]):
                    tokens = {event["actor"]: event["detail"] for event in events[position + 1:]
                              if event["event"] == "RELEASE_TOKEN"}
                    if tokens != CATALOG["release_tokens"]:
                        raise GovernanceError("Stage 3 requires both current release tokens before review.")
            elif any(event["event"] == "ARTIFACT_BOUND" for event in events):
                raise GovernanceError("The run has bound artifacts and requires artifact_id and checker.")
            if not _evidence(events, refs, artifact_id, position):
                raise GovernanceError("PASS requires current, same-run ledger evidence with a successful exit.")

        try:
            if artifact_id:
                self.ledger.record_event(
                    run_id, _profile(verdict.get("checker")), "CHECKPOINT_PASSED",
                    json.dumps({"evidence_ids": refs}), artifact_id, validate=validate,
                )
            else:
                validate(self.ledger.list_events(run_id))
        except GovernanceError as exc:
            return {**result, "reason": str(exc)}
        return {**result, "accepted": True, "reason": "Evidence and current checkpoint validated."}

    def block(self, run_id: str, *, actor: str, reason: str, scope: str | None = None) -> dict:
        """Declare a block under the holder’s exact catalog scope, with a separate rationale."""
        self._stages(run_id)
        author = _profile(actor)
        _require_text(reason, "Blocking reason", 240)
        for authority in ("hard_veto", "domain_block"):
            if canon_scope := CATALOG[authority].get(author):
                break
        else:
            raise GovernanceError("This persona has no veto or domain block authority.")
        if scope is not None and scope != canon_scope:
            raise GovernanceError("The blocker requested a scope outside their catalog authority.")
        reference = f"B-{uuid.uuid4().hex}"
        self.ledger.record_event(run_id, author, authority.upper(),
                                 json.dumps({"scope": canon_scope, "reason": reason}, ensure_ascii=False), reference)
        return {"blocked": True, "block_id": reference, "release_authorized": False}

    def retract(self, run_id: str, *, actor: str, block_id: str, evidence_id: str) -> None:
        self._stages(run_id)
        author = _profile(actor)

        def validate(events: list[dict]) -> None:
            block = _active_blocks(events).get(block_id)
            if not block or block[0]["actor"] != author:
                raise GovernanceError("Only the original holder may retract an active block.")
            if not _evidence(events, [evidence_id], None, block[1]):
                raise GovernanceError("Retraction requires validated new evidence recorded after the block.")

        self.ledger.record_event(run_id, author, "BLOCK_RETRACTED", evidence_id, block_id, validate=validate)

    def resolve_domain_conflict(self, run_id: str, *, actor: str, blocks: tuple[str, ...], reason: str) -> None:
        self._stages(run_id)
        author = _profile(actor)
        _require_text(reason, "Tie-breaker reason", 240)

        def validate(events: list[dict]) -> None:
            active = _active_blocks(events)
            records = [active[ref][0] for ref in set(blocks) if ref in active]
            if author != "XYN-01" or len(records) != len(blocks) or len({row["actor"] for row in records}) < 2:
                raise GovernanceError("Ritsuka can resolve a conflict between at least two active Domain Block holders.")
            if any(event["event"] != "DOMAIN_BLOCK" for event in records):
                raise GovernanceError("A Domain Block tie-break cannot retract a Hard Veto.")

        self.ledger.record_event(run_id, author, "DOMAIN_TIE_BREAK",
                                 json.dumps({"blocks": blocks, "reason": reason}, ensure_ascii=False), validate=validate)

    def record_admission(
        self, run_id: str, *, actor: str, verdict: str, evidence_id: str = "", reason: str,
    ) -> None:
        self._stages(run_id)
        author = _profile(actor)
        _require_text(reason, "Admission reason", 240)
        if author not in CATALOG["admission_checkers"] or verdict not in {Verdict.PASS.value, BOUNCE}:
            raise GovernanceError("Only named admission checkers may issue PASS or BOUNCE for admission.")

        def validate(events: list[dict]) -> None:
            if verdict == Verdict.PASS.value and not _evidence(events, [evidence_id], "", _last_revision(events)):
                raise GovernanceError("Admission PASS requires existing, successful ledger evidence.")

        self.ledger.record_event(run_id, author, "ADMISSION_CHECK", json.dumps(
            {"verdict": verdict, "reason": reason, "evidence_id": evidence_id}, ensure_ascii=False,
        ), validate=validate)

    def certify_release_token(self, run_id: str, *, actor: str, token: str, evidence_id: str) -> None:
        stages = self._stages(run_id)
        author = _profile(actor)
        if 3 not in stages or CATALOG["release_tokens"].get(author) != token:
            raise GovernanceError("Release token must belong to its named issuer and a release-tier run.")

        def validate(events: list[dict]) -> None:
            if not _evidence(events, [evidence_id], "", _last_revision(events)):
                raise GovernanceError("Release token requires existing, successful ledger evidence.")

        self.ledger.record_event(run_id, author, "RELEASE_TOKEN", token, evidence_id, validate=validate)

    def finalize(self, run_id: str, *, business_decision: bool = False) -> dict:
        stages = self._stages(run_id)
        events = self.ledger.list_events(run_id)
        current = events[_last_revision(events) + 1:]
        admissions = {event["actor"]: json.loads(event["detail"])["verdict"] for event in current
                      if event["event"] == "ADMISSION_CHECK"}
        artifacts = [event["evidence_ref"] for event in events if event["event"] == "ARTIFACT_BOUND"]
        tokens = {event["actor"]: event["detail"] for event in current if event["event"] == "RELEASE_TOKEN"}
        try:
            pending = any(self._expected_checker(stages, events, artifact) for artifact in artifacts)
        except GovernanceError:
            pending = True
        blockers = (
            bool(_active_blocks(events)), not artifacts or pending,
            any(event["event"] == "RUN_INVALIDATED" for event in events),
            any(admissions.get(actor) != Verdict.PASS.value for actor in CATALOG["admission_checkers"]),
            3 in stages and tokens != CATALOG["release_tokens"],
        )
        verdict = BOUNCE if any(blockers) else DECISION_REQUEST if business_decision else STAGE4_PASS
        return {"verdict": verdict, "release_authorized": False}

    def invalidate_run(self, run_id: str, *, reason: str) -> None:
        self._stages(run_id)
        _require_text(reason, "Invalidation reason", 240)
        self.ledger.record_event(run_id, "XYN-01", "RUN_INVALIDATED", reason)

    def break_glass(self, run_id: str, *, actor: str, approvers: tuple[str, ...], reason: str) -> dict:
        self._stages(run_id)
        author = _profile(actor)
        _require_text(reason, "Emergency reason", 240)
        policy = CATALOG["break_glass"]
        approved = ["HANDLER" if person == "HANDLER" else _profile(person) for person in approvers]
        if author != "XYN-01" or sorted(approved) != sorted(policy["approvers"]):
            raise GovernanceError("Emergency hotfix requires explicit approval by Ritsuka and the Human Handler.")
        outcome = {"post_hoc_audit_required": True, "post_hoc_audit_by": policy["post_hoc_audit_by"],
                   "debt_ledger_by": policy["debt_ledger_by"], "release_authorized": False}
        self.ledger.record_event(run_id, author, "BREAK_GLASS", json.dumps(
            {"approvers": approved, "reason": reason, "debt_priority": "highest", **outcome},
            ensure_ascii=False,
        ))
        return outcome


class _Unchanged(Exception):
    """Internal signal to avoid recording an unchanged artifact."""
