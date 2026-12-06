"""Canonical policy and ledger-backed Phase E enforcement."""
from __future__ import annotations

import json

import pytest

from core.evidence.ledger import Ledger
from core.governance.engine import (
    BOUNCE, CATALOG, DECISION_REQUEST, STAGE4_PASS, GovernanceEngine, GovernanceError,
    parse_review_verdict, reviewer_chain,
)
from core.qa.ledger_review import review_artifact
from core.routing.front_door import Tier
from tools.generators.compile_governance import ROOT, compile_policy


@pytest.fixture
def engine(tmp_path):
    ledger = Ledger(tmp_path / "governance.db")
    try:
        yield GovernanceEngine(ledger)
    finally:
        ledger.close()


def route(engine, tier=Tier.PATCH):
    return engine.route(tier.value, "Review controlled fixture.")["run_id"]


def log(engine, run_id, artifact_id="", code=0):
    return engine.log_evidence(run_id, command="verify fixture", exit_code=code,
                               summary="Fixture hashes reconciled.", artifact_id=artifact_id)["evidence_id"]


def verdict(engine, run_id, evidence_id, checker=None):
    payload = {"verdict": "PASS", "evidence_id": evidence_id}
    if checker:
        payload.update(artifact_id="artifact", checker=checker)
    return engine.check_verdict(run_id, payload)


def bind(engine, run_id, maker="kanade"):
    engine.bind_artifact(run_id, artifact_id="artifact", makers=(maker,), fingerprint="first")


def test_governance_catalog_compiles_from_bible_and_runtime():
    assert compile_policy(ROOT) == CATALOG
    assert set(CATALOG["hard_veto"]) == {"XYN-02", "XYN-14", "XYN-15", "XYN-16"}
    assert set(CATALOG["domain_block"]) == {"XYN-05", "XYN-06", "XYN-08", "XYN-10", "XYN-21"}
    assert CATALOG["release_tokens"] == {"XYN-10": "INFRA_ROLLBACK_READY", "XYN-21": "PERF_A11Y_PASS"}
    assert CATALOG["build_chains"]["1C"]["participants"] == ["XYN-06", "XYN-05", "XYN-08", "XYN-06"]
    assert CATALOG["build_chains"]["1D"]["participants"] == ["XYN-10", "XYN-13", "XYN-11", "XYN-06"]
    assert CATALOG["stage4_tokens"] == ["PASS-to-Handler", "BOUNCE", "DECISION-REQUEST"]


def test_hard_veto_only_holder_can_retract_after_new_evidence(engine):
    run_id = route(engine)
    earlier = log(engine, run_id)
    block_id = engine.block(run_id, actor="sae", reason="Security review found missing evidence.")["block_id"]
    newer = log(engine, run_id)
    with pytest.raises(GovernanceError, match="original holder"):
        engine.retract(run_id, actor="ritsuka", block_id=block_id, evidence_id=newer)
    with pytest.raises(GovernanceError, match="after the block"):
        engine.retract(run_id, actor="sae", block_id=block_id, evidence_id=earlier)
    assert not verdict(engine, run_id, newer)["accepted"]
    engine.retract(run_id, actor="sae", block_id=block_id, evidence_id=newer)
    assert verdict(engine, run_id, newer)["accepted"]


def test_veto_clearing_never_releases_and_tie_break_cannot_clear_hard_veto(engine):
    run_id = route(engine)
    first = engine.block(run_id, actor="yukari", reason="Scope limits missing.")
    with pytest.raises(GovernanceError, match="outside their catalog"):
        engine.block(run_id, actor="kanade", reason="Unrelated issue.", scope="Release")
    second = engine.block(run_id, actor="kanade", reason="Unsafe state transition.")
    third = engine.block(run_id, actor="tamaki", reason="Rollback inaccessible.")
    with pytest.raises(GovernanceError, match="Hard Veto"):
        engine.resolve_domain_conflict(run_id, actor="ritsuka", blocks=(first["block_id"], second["block_id"]),
                                       reason="Assess conflict.")
    engine.resolve_domain_conflict(run_id, actor="ritsuka", blocks=(second["block_id"], third["block_id"]),
                                   reason="Use the recorded transaction rollback.")
    engine.retract(run_id, actor="yukari", block_id=first["block_id"], evidence_id=log(engine, run_id))
    assert not first["release_authorized"]
    assert engine.finalize(run_id) == {"verdict": BOUNCE, "release_authorized": False}


def test_maker_cannot_check_and_chain_uses_generated_order(engine):
    run_id = route(engine, Tier.FEATURE)
    bind(engine, run_id)
    evidence_id = log(engine, run_id, "artifact")
    assert engine.next_checker(run_id, "artifact") == "xyn-08-db"
    assert not verdict(engine, run_id, evidence_id, "05_xyn_kanade-backend")["accepted"]
    assert not verdict(engine, run_id, evidence_id, "rinne")["accepted"]
    assert verdict(engine, run_id, evidence_id, "tamaki")["accepted"]
    assert engine.next_checker(run_id, "artifact") == "xyn-13-test"
    assert verdict(engine, run_id, evidence_id, "rinne")["accepted"]
    assert engine.next_checker(run_id, "artifact") == "xyn-15-sec"


def test_pass_rejects_missing_other_run_failed_and_legacy_evidence(engine):
    run_id = route(engine)
    known = log(engine, run_id)
    wrong_run = log(engine, route(engine))
    failed = log(engine, run_id, code=1)
    for evidence in ("", "E-invented", wrong_run, failed):
        assert not verdict(engine, run_id, evidence)["accepted"]
    assert not engine.check_verdict(run_id, parse_review_verdict("VERDICT: PASS"))["accepted"]
    assert engine.check_verdict(run_id, {"verdict": "PASS", "evidence_ids": [known]})["accepted"]
    assert not engine.check_verdict(run_id, {"verdict": "PASS-to-Handler", "evidence_ids": [known]})["accepted"]


def test_tier_selects_peer_feature_stage2_and_release_readiness(engine):
    patch = engine.route(Tier.PATCH.value, "Fix typo.")
    feature = engine.route(Tier.FEATURE.value, "Build feature.")
    release = engine.route(Tier.RELEASE.value, "Plan release.")
    assert patch["stages"] == [0, 1, 4, 5]
    assert feature["stages"] == [0, 1, 2, 4, 5]
    assert release["stages"] == list(range(7))
    assert reviewer_chain(("kanade",), Tier.PATCH.value) == ("xyn-08-db",)
    assert reviewer_chain(("kanade",), Tier.FEATURE.value) == ("xyn-08-db", "xyn-13-test", "xyn-15-sec", "xyn-14-aud")
    assert reviewer_chain(("kanade",), Tier.RELEASE.value)[-1] == "xyn-16-rel"
    run_id = release["run_id"]
    bind(engine, run_id)
    evidence_id = log(engine, run_id, "artifact")
    for checker in reviewer_chain(("kanade",), Tier.FEATURE.value):
        assert verdict(engine, run_id, evidence_id, checker)["accepted"]
    assert not verdict(engine, run_id, evidence_id, "kaname")["accepted"]
    release_evidence = log(engine, run_id)
    for actor, token in CATALOG["release_tokens"].items():
        engine.certify_release_token(run_id, actor=actor, token=token, evidence_id=release_evidence)
    assert verdict(engine, run_id, evidence_id, "kaname")["accepted"]
    assert engine.finalize(run_id)["verdict"] == BOUNCE


def test_break_glass_requires_joint_authorization_and_auditable_debt(engine):
    run_id = route(engine, Tier.RELEASE)
    for actor, approvers, reason in [
        ("ritsuka", ("ritsuka",), "Production outage."),
        ("sae", ("ritsuka", "HANDLER"), "Production outage."),
        ("ritsuka", ("ritsuka", "HANDLER"), ""),
    ]:
        with pytest.raises(GovernanceError):
            engine.break_glass(run_id, actor=actor, approvers=approvers, reason=reason)
    assert not any(event["event"] == "BREAK_GLASS" for event in engine.ledger.list_events(run_id))
    result = engine.break_glass(run_id, actor="ritsuka", approvers=("ritsuka", "HANDLER"),
                                reason="Production outage. Restore availability.")
    assert result["post_hoc_audit_required"] and not result["release_authorized"]
    record, = [event for event in engine.ledger.list_events(run_id) if event["event"] == "BREAK_GLASS"]
    detail = json.loads(record["detail"])
    assert record["actor"] == "XYN-01"
    assert detail["reason"] == "Production outage. Restore availability."
    assert detail["post_hoc_audit_by"] == "XYN-14"
    assert detail["debt_ledger_by"] == "XYN-18" and detail["debt_priority"] == "highest"


def test_checker_who_edits_becomes_maker_and_forces_replacement(engine):
    run_id = route(engine)
    workspace = ["before"]
    calls = []

    def runner(checker, prompt):
        calls.append(checker)
        if checker == "xyn-08-db":
            workspace.append("Modified by the checker.")
        evidence_id = prompt.split("evidence_id: ")[1].split()[0]
        return 0, json.dumps({"verdict": "PASS", "evidence_id": evidence_id}), ""

    trace = review_artifact(
        engine, run_id, artifact_id="artifact", makers=("kanade",),
        task="Review", deliverable="Tracked artifact", runner=runner, snapshot=lambda: repr(workspace),
    )
    assert calls == ["xyn-08-db", "xyn-06-api"]
    assert trace["final_verdict"] == "PASS" and trace["reviewer"] == "xyn-06-api"
    events = engine.ledger.list_events(run_id)
    assert [event["actor"] for event in events if event["event"] == "CHECKPOINT_PASSED"] == ["XYN-06"]
    edited, = [event for event in events if event["event"] == "CHECKER_BECAME_MAKER"]
    assert json.loads(edited["detail"])["makers"] == ["XYN-05", "XYN-08"]


def test_reika_mapping_is_canonical_and_provisional_guard_still_blocks(engine, monkeypatch):
    assert CATALOG["reviewers"]["XYN-14"]["status"] == "CANONICAL"
    assert CATALOG["reviewers"]["XYN-14"]["candidates"] == ["XYN-15", "XYN-16"]
    assert reviewer_chain(("reika",), Tier.PATCH.value) == ("xyn-15-sec",)
    monkeypatch.setitem(CATALOG["reviewers"], "XYN-14", {**CATALOG["reviewers"]["XYN-14"], "status": "PROVISIONAL"})
    with pytest.raises(GovernanceError, match="PROVISIONAL"):
        reviewer_chain(("reika",), Tier.PATCH.value)
    monkeypatch.undo()
    run_id = route(engine)
    bind(engine, run_id)
    evidence_id = log(engine, run_id, "artifact")
    assert verdict(engine, run_id, evidence_id, "tamaki")["accepted"]
    for actor in ("rinne", "yuzuki"):
        with pytest.raises(GovernanceError, match="no veto"):
            engine.block(run_id, actor=actor, reason="Administrative deficiency.")
    good = log(engine, run_id)
    engine.record_admission(run_id, actor="rinne", verdict="PASS", evidence_id=good, reason="QA assessed.")
    engine.record_admission(run_id, actor="yuzuki", verdict=BOUNCE, reason="Ledger conflict.")
    assert engine.finalize(run_id)["verdict"] == BOUNCE
    engine.record_admission(run_id, actor="yuzuki", verdict="PASS", evidence_id=good, reason="Ledger clear.")
    assert engine.finalize(run_id) == {"verdict": STAGE4_PASS, "release_authorized": False}
    assert engine.finalize(run_id, business_decision=True)["verdict"] == DECISION_REQUEST
    engine.revise_artifact(run_id, artifact_id="artifact", maker="kanade", fingerprint="new bytes")
    assert not verdict(engine, run_id, evidence_id, "tamaki")["accepted"]
    assert verdict(engine, run_id, log(engine, run_id, "artifact"), "tamaki")["accepted"]
    assert engine.finalize(run_id)["verdict"] == BOUNCE


def test_reissued_admission_and_release_tokens_reject_old_evidence(engine):
    run_id = route(engine, Tier.RELEASE)
    bind(engine, run_id)
    earlier = log(engine, run_id)
    engine.revise_artifact(run_id, artifact_id="artifact", maker="kanade", fingerprint="changed artifact")
    with pytest.raises(GovernanceError, match="successful ledger evidence"):
        engine.record_admission(run_id, actor="rinne", verdict="PASS", evidence_id=earlier, reason="Old check.")
    with pytest.raises(GovernanceError, match="successful ledger evidence"):
        engine.certify_release_token(run_id, actor="ritsuko", token="INFRA_ROLLBACK_READY", evidence_id=earlier)


def test_authorized_checkpoint_records_operative_hard_veto(engine):
    run_id = route(engine, Tier.FEATURE)

    def runner(checker, prompt):
        if checker == "xyn-15-sec":
            return 0, '{"verdict":"HARD_VETO","rationale":"Authentication evidence is missing."}', ""
        evidence_id = prompt.split("evidence_id: ")[1].split()[0]
        return 0, json.dumps({"verdict": "PASS", "evidence_id": evidence_id}), ""

    trace = review_artifact(
        engine, run_id, artifact_id="artifact", makers=("kanade",),
        task="Review", deliverable="Tracked artifact", runner=runner, snapshot=lambda: "unchanged",
    )
    assert trace["final_verdict"] == "HARD_VETO" and not trace["is_approved"]
    event, = [event for event in engine.ledger.list_events(run_id) if event["event"] == "HARD_VETO"]
    assert event["actor"] == "XYN-15" and event["evidence_ref"] == trace["block_id"]
    later = log(engine, run_id, "artifact")
    assert not verdict(engine, run_id, later, "sae")["accepted"]
    engine.retract(run_id, actor="sae", block_id=trace["block_id"], evidence_id=later)
    assert verdict(engine, run_id, later, "sae")["accepted"]

def test_release_gate_refuses_to_substitute_for_kaname_when_maker(engine):
    run_id = route(engine, Tier.RELEASE)
    bind(engine, run_id, maker="kaname")
    evidence_id = log(engine, run_id, "artifact")
    for checker in reviewer_chain(("kaname",), Tier.FEATURE.value):
        assert verdict(engine, run_id, evidence_id, checker)["accepted"]
    release_evidence = log(engine, run_id)
    for actor, token in CATALOG["release_tokens"].items():
        engine.certify_release_token(run_id, actor=actor, token=token, evidence_id=release_evidence)
    with pytest.raises(GovernanceError, match="Mandatory stage checker XYN-16"):
        engine.next_checker(run_id, "artifact")
    assert not verdict(engine, run_id, evidence_id, "reika")["accepted"]
    assert engine.finalize(run_id)["verdict"] == BOUNCE
