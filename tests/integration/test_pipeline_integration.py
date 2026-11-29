"""Integration tests for the consolidated OrchestrationPipeline with MockRunner."""
from __future__ import annotations

import tempfile
import pathlib
from core.evidence.ledger import Ledger
from core.governance.engine import GovernanceEngine
from core.orchestration.pipeline import OrchestrationPipeline
from core.orchestration.runner import MockRunner


def test_pipeline_normal_specialist_workflow(governed_workspace, governed_pass):
    with tempfile.TemporaryDirectory() as td:
        runs_dir = pathlib.Path(td)

        def mock_handler(profile, prompt):
            if profile is None:
                # Controller routing or synthesis
                if "Available Specialists:" in prompt:
                    return 0, '{"lead": "03_xyn_fuyuka-researcher", "support": ["18_xyn_yuzuki-context"], "reasoning": "Riset"}\n', ""
                else:
                    return 0, "Berdasarkan analisis konseptual dengan asumsi metodologis, Survei B lebih luas.", ""
            elif profile == "03_xyn_fuyuka-researcher":
                return 0, "Hasil riset metodologi sampling konseptual.", ""
            elif profile == "18_xyn_yuzuki-context":
                return 0, "Konteks historis dan batasan observasi.", ""
            elif "Ledger evidence_id:" in prompt:
                return governed_pass(prompt)
            return 0, "default", ""

        runner = MockRunner(handler=mock_handler)
        pipeline = OrchestrationPipeline(runner=runner, runs_dir=runs_dir, workspace=governed_workspace)

        report = pipeline.run("Bandingkan survei A dan B secara konseptual")
        assert report["status"] == "SUCCESS"
        assert report["routing"]["lead"] == "03_xyn_fuyuka-researcher"
        assert len(report["specialist_runs"]) == 2
        assert len(report["qa_runs"]) == 1
        assert report["routing"]["governance"]["verdict"] == "PASS-to-Handler"
        assert [step["reviewer"] for step in report["qa_runs"][0]["history"]] == [
            "xyn-09-ai", "xyn-13-test", "xyn-15-sec", "xyn-14-aud",
        ]
        assert "Alur: Ritsuka" in report["synthesis"]
        assert report["evidence_id"].startswith("EVID-")

        # Verify saved report
        saved_files = list(runs_dir.glob("xyn-*.json"))
        assert len(saved_files) == 1


def test_pipeline_casual_chat_without_specialists():
    with tempfile.TemporaryDirectory() as td:
        runs_dir = pathlib.Path(td)

        def mock_handler(profile, prompt):
            if profile is None:
                if "Available Specialists:" in prompt:
                    return 0, '{"lead": null, "support": [], "reasoning": "Casual greeting"}\n', ""
                else:
                    return 0, "Halo juga! Ada yang bisa dibantu hari ini?", ""
            return 0, "", ""

        runner = MockRunner(handler=mock_handler)
        pipeline = OrchestrationPipeline(runner=runner, runs_dir=runs_dir)

        report = pipeline.run("Halo selamat pagi!")
        assert report["status"] == "SUCCESS"
        assert report["routing"]["lead"] is None
        assert len(report["specialist_runs"]) == 0
        assert len(report["qa_runs"]) == 0
        assert "Halo juga" in report["synthesis"]


def test_pipeline_qa_rejection(governed_workspace):
    with tempfile.TemporaryDirectory() as td:
        runs_dir = pathlib.Path(td)

        def mock_handler(profile, prompt):
            if profile is None:
                return 0, '{"lead": "05_xyn_kanade-backend", "support": [], "reasoning": "Backend"}\n', ""
            elif profile == "05_xyn_kanade-backend":
                return 0, "Draft kode bermasalah.", ""
            elif profile == "xyn-08-db":
                return 0, '{"verdict":"FAIL","rationale":"Unsafe memory behavior in the supplied solution."}', ""
            return 0, "", ""

        runner = MockRunner(handler=mock_handler)
        pipeline = OrchestrationPipeline(runner=runner, runs_dir=runs_dir)

        pipeline.workspace = governed_workspace
        report = pipeline.run("Buat service baru")
        assert report["status"] == "NOT_TESTED"
        assert report["error"] == "QA_REJECTED"
        assert report["routing"]["governance"]["verdict"] == "BOUNCE"
        assert report["qa_runs"][0]["final_verdict"] == "FAIL"

def test_pipeline_replacement_checker_reviews_actual_revised_diff(tmp_path, governed_workspace, governed_pass):
    tracked = governed_workspace / "artifact.txt"
    calls = []

    def handler(profile, prompt):
        if "independent governance checkpoint" in prompt:
            calls.append(profile)
            if profile == "xyn-08-db":
                tracked.write_text("changed by Tamaki\n", encoding="utf-8")
            else:
                assert profile == "xyn-06-api"
                assert "+changed by Tamaki" in prompt
            return governed_pass(prompt)
        if "Ledger evidence_id:" in prompt:
            return governed_pass(prompt)
        return 0, "Observed workspace and fixture summary.", ""

    pipeline = OrchestrationPipeline(MockRunner(handler), tmp_path, workspace=governed_workspace)
    report = pipeline.run("xyn @kanade fix a typo")
    assert report["status"] == "SUCCESS"
    assert calls == ["xyn-08-db", "xyn-06-api"]
    assert report["qa_runs"][0]["reviewer"] == "xyn-06-api"


def test_pipeline_invalidates_run_if_synthesis_edits_reviewed_workspace(tmp_path, governed_workspace, governed_pass):
    tracked = governed_workspace / "artifact.txt"

    def handler(profile, prompt):
        if "Ledger evidence_id:" in prompt:
            return governed_pass(prompt)
        if profile is None:
            assert "Do not modify the reviewed workspace." in prompt
            tracked.write_text("changed during synthesis\n", encoding="utf-8")
            return 0, "Unverified changes during synthesis.", ""
        return 0, "Original fixture examined.", ""

    pipeline = OrchestrationPipeline(MockRunner(handler), tmp_path, workspace=governed_workspace)
    report = pipeline.run("xyn @kanade fix a typo")
    gate = report["routing"]["governance"]
    assert report["status"] == "NOT_TESTED"
    assert report["error"] == "SYNTHESIS_ARTIFACT_CHANGED"
    assert gate["verdict"] == "BOUNCE"
    ledger = Ledger(tmp_path / "governance.db")
    try:
        assert GovernanceEngine(ledger).finalize(gate["run_id"])["verdict"] == "BOUNCE"
        assert any(event["event"] == "RUN_INVALIDATED" for event in ledger.list_events(gate["run_id"]))
    finally:
        ledger.close()
