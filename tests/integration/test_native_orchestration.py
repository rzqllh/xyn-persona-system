"""Exercise local competency loading and canonical governance in one feature fixture."""
from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from core.evidence.ledger import Ledger
from core.governance.engine import BOUNCE, DECISION_REQUEST, STAGE4_PASS, GovernanceEngine, GovernanceError
from core.routing.front_door import Tier, parse_invocation, select_tier
from core.routing.roster import normalize_profile_id
from core.routing.router import RoutingError, validate_routing_plan
from xyn.competencies import read_resource


ROOT = Path(__file__).resolve().parents[2]


def test_local_import_feature_reconciles_roles_evidence_and_owner_decision(tmp_path):
    invocation = parse_invocation("xyn Plan a new endpoint for retry-safe imports, using local fixtures.")
    assert invocation is not None
    assert select_tier(invocation) is Tier.FEATURE

    lead, support, _ = validate_routing_plan({
        "lead": "kotone",
        "support": ["yukari", "kanade", "kotone", "tamaki"],
        "reasoning": "Specify duplicate semantics before implementing storage and API behavior.",
    })
    assert (lead, support) == ("kotone", ["yukari", "kanade"])
    with pytest.raises(RoutingError, match="Unauthorized or unknown"):
        validate_routing_plan({"lead": "ritsuka", "support": []})

    for persona in ("ritsuka", lead, *support, "tamaki", "rinne"):
        profile = normalize_profile_id(persona)
        assert profile is not None
        assert read_resource(ROOT, profile[:6].upper()).startswith("---\n")

    ledger = Ledger(tmp_path / "governance.db")
    try:
        engine = GovernanceEngine(ledger)
        run = engine.route(Tier.FEATURE.value, invocation.task)
        run_id = run["run_id"]
        assert run["stages"] == [0, 1, 2, 4, 5]

        artifact_id = "import-api-contract"
        fingerprint = hashlib.sha256(b"scope caller and key; reject a changed request fingerprint").hexdigest()
        engine.bind_artifact(run_id, artifact_id=artifact_id, makers=("kanade", "kotone"), fingerprint=fingerprint)
        ref = engine.log_evidence(
            run_id, command="fixture contract inspection", exit_code=0,
            summary="Synthetic evidence for governance transitions only.", artifact_id=artifact_id,
        )["evidence_id"]

        def check(persona, evidence=ref):
            return engine.check_verdict(run_id, {
                "verdict": "PASS", "checker": persona, "artifact_id": artifact_id, "evidence_id": evidence,
            })["accepted"]

        assert not check("kanade")
        assert not check("rinne")
        assert engine.finalize(run_id)["verdict"] == BOUNCE
        assert check("tamaki")
        assert check("rinne")

        block = engine.block(run_id, actor="sae", reason="Retry log discloses original import data.")["block_id"]
        assert not check("sae")
        assert engine.finalize(run_id)["verdict"] == BOUNCE

        changed = hashlib.sha256(b"retry logs contain only key digest and outcome").hexdigest()
        engine.revise_artifact(run_id, artifact_id=artifact_id, maker="kanade", fingerprint=changed)
        fix_ref = engine.log_evidence(
            run_id, command="fixture retry log inspection", exit_code=0,
            summary="Synthetic revised evidence for the recorded security block.", artifact_id=artifact_id,
        )["evidence_id"]
        with pytest.raises(GovernanceError, match="original holder"):
            engine.retract(run_id, actor="ritsuka", block_id=block, evidence_id=fix_ref)
        engine.retract(run_id, actor="sae", block_id=block, evidence_id=fix_ref)
        assert not check("tamaki")
        for persona in ("tamaki", "rinne", "sae", "reika"):
            assert check(persona, fix_ref)

        admission_ref = engine.log_evidence(
            run_id, command="fixture admission inspection", exit_code=0,
            summary="Synthetic completed governance chain used to exercise admission.",
        )["evidence_id"]
        for persona in ("rinne", "yuzuki"):
            engine.record_admission(run_id, actor=persona, verdict="PASS", evidence_id=admission_ref, reason="Fixture")
        assert engine.finalize(run_id, business_decision=True) == {
            "verdict": DECISION_REQUEST, "release_authorized": False,
        }
        assert engine.finalize(run_id) == {"verdict": STAGE4_PASS, "release_authorized": False}
    finally:
        ledger.close()
