"""Integration tests for the consolidated OrchestrationPipeline with MockRunner."""
from __future__ import annotations

import json
import pathlib
import stat
import subprocess
import tempfile
from types import SimpleNamespace

import pytest

from core.evidence.ledger import Ledger
from core.governance.engine import GovernanceEngine
from core.orchestration.inspection import MAX_UNTRACKED_FILE_BYTES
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



def test_pipeline_checker_and_admissions_inspect_new_workspace_text(tmp_path, governed_workspace, governed_pass):
    observed = {"checkpoint": [], "admission": []}
    artifact = {"path": "new-artifact.txt", "content": "New artifact content\n[REDACTED_CONFIDENTIAL]\n"}

    def handler(profile, prompt):
        if "independent governance checkpoint" in prompt:
            evidence = prompt.split("Current untracked text artifacts (JSON path and content):\n", 1)[1]
            observed["checkpoint"].append(json.loads(evidence))
        elif "Observed checkpoint summary: " in prompt:
            summary = json.loads(prompt.split("Observed checkpoint summary: ", 1)[1])
            evidence = summary[0]["final_deliverable"].split(
                "Current untracked text artifacts (JSON path and content):\n", 1,
            )[1]
            observed["admission"].append(json.loads(evidence))
        if "Ledger evidence_id:" in prompt:
            assert "Staged changes (HEAD to index):" in prompt
            assert "+Staged edit hidden by the worktree" in prompt
            assert "Unstaged changes (index to workspace):" in prompt
            assert "-Staged edit hidden by the worktree" in prompt
            assert "demo-credential-value" not in prompt
            assert "protected fixture" not in prompt
            return governed_pass(prompt)
        if profile is not None:
            tracked = governed_workspace / "artifact.txt"
            original = tracked.read_bytes()
            tracked.write_text("Staged edit hidden by the worktree\n", encoding="utf-8")
            subprocess.run(["git", "add", tracked.name], cwd=governed_workspace, check=True)
            tracked.write_bytes(original)
            (governed_workspace / artifact["path"]).write_text(
                "New artifact content\npassword: demo-credential-value\n", encoding="utf-8", newline="\n",
            )
            (governed_workspace / ".env.test").write_text("protected fixture", encoding="utf-8")
            protected = governed_workspace / "credentials"
            protected.mkdir()
            (protected / "hidden.txt").write_text("protected fixture", encoding="utf-8")
        return 0, "The specialist created an artifact.", ""

    pipeline = OrchestrationPipeline(MockRunner(handler), tmp_path, workspace=governed_workspace)
    report = pipeline.run("xyn @kanade fix a typo")
    assert report["status"] == "SUCCESS"
    assert observed == {"checkpoint": [[artifact]], "admission": [[artifact], [artifact]]}


@pytest.mark.parametrize(
    ("kind", "reason"),
    [
        ("untracked-binary", "contains binary data"),
        ("untracked-oversize", "per-file review byte limit"),
        ("untracked-symlink", "symlink or reparse point"),
        ("tracked-binary", "contains a binary change"),
        ("staged-binary-net-clean", "contains a binary change"),
    ],
)
def test_pipeline_bounces_when_artifact_cannot_be_reviewed(
    tmp_path, governed_workspace, monkeypatch, kind, reason,
):
    artifact = governed_workspace / "new-artifact"
    if kind == "untracked-symlink":
        outside = tmp_path / "outside.txt"
        outside.write_text("Outside workspace", encoding="utf-8")
        try:
            artifact.symlink_to(outside)
        except OSError:
            # Windows may withhold symlink creation privileges from the test process.
            # Exercise the reparse-point branch against a Git-visible fixture on that host.
            artifact.write_text("Fixture for reparse metadata", encoding="utf-8")
            original_lstat = pathlib.Path.lstat

            def fixture_lstat(path, *args, **kwargs):
                if path == artifact:
                    return SimpleNamespace(st_mode=stat.S_IFREG, st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
                return original_lstat(path, *args, **kwargs)

            monkeypatch.setattr(pathlib.Path, "lstat", fixture_lstat)

    def handler(profile, prompt):
        assert "Ledger evidence_id:" not in prompt
        assert profile is not None
        if kind == "untracked-oversize":
            artifact.write_bytes(b"a" * (MAX_UNTRACKED_FILE_BYTES + 1))
        elif kind == "staged-binary-net-clean":
            tracked = governed_workspace / "artifact.txt"
            original = tracked.read_bytes()
            tracked.write_bytes(b"\0\x01")
            subprocess.run(["git", "add", tracked.name], cwd=governed_workspace, check=True)
            tracked.write_bytes(original)
        elif kind != "untracked-symlink":
            artifact.write_bytes(b"\0\x01")
        if kind == "tracked-binary":
            subprocess.run(["git", "add", "new-artifact"], cwd=governed_workspace, check=True)
        return 0, "The specialist claims the artifact is correct.", ""

    pipeline = OrchestrationPipeline(MockRunner(handler), tmp_path, workspace=governed_workspace)
    report = pipeline.run("xyn @kanade fix a typo")
    gate = report["routing"]["governance"]
    assert report["status"] == "NOT_TESTED"
    assert gate["verdict"] == "BOUNCE"
    assert report["qa_runs"][0]["final_verdict"] == "BLOCKED"
    assert reason in report["qa_runs"][0]["error"]
    ledger = Ledger(tmp_path / "governance.db")
    try:
        assert any(event["event"] == "RUN_INVALIDATED" for event in ledger.list_events(gate["run_id"]))
    finally:
        ledger.close()



def test_pipeline_invalidates_if_checker_creates_unreviewable_artifact(tmp_path, governed_workspace, governed_pass):
    def handler(profile, prompt):
        if "independent governance checkpoint" in prompt:
            (governed_workspace / "unreviewable.bin").write_bytes(b"\0\x01")
            return governed_pass(prompt)
        assert "Ledger evidence_id:" not in prompt
        return 0, "Observed workspace and fixture summary.", ""

    pipeline = OrchestrationPipeline(MockRunner(handler), tmp_path, workspace=governed_workspace)
    report = pipeline.run("xyn @kanade fix a typo")
    gate = report["routing"]["governance"]
    assert report["status"] == "NOT_TESTED"
    assert "contains binary data" in report["qa_runs"][0]["error"]
    ledger = Ledger(tmp_path / "governance.db")
    try:
        assert GovernanceEngine(ledger).finalize(gate["run_id"])["verdict"] == "BOUNCE"
        event_names = {event["event"] for event in ledger.list_events(gate["run_id"])}
        assert "RUN_INVALIDATED" in event_names
        assert "CHECKER_BECAME_MAKER" in event_names
    finally:
        ledger.close()
