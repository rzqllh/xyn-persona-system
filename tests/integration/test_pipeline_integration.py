"""Integration tests for the consolidated OrchestrationPipeline with MockRunner."""
from __future__ import annotations

import tempfile
import pathlib
import pytest
from core.orchestration.pipeline import OrchestrationPipeline
from core.orchestration.runner import MockRunner


def test_pipeline_normal_specialist_workflow():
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
            elif profile == "13_xyn_rinne-tester":
                return 0, "Metodologi dan asumsi konseptual telah diverifikasi.\nVERDICT: PASS", ""
            return 0, "default", ""

        runner = MockRunner(handler=mock_handler)
        pipeline = OrchestrationPipeline(runner=runner, runs_dir=runs_dir)

        report = pipeline.run("Bandingkan survei A dan B secara konseptual")
        assert report["status"] == "SUCCESS"
        assert report["routing"]["lead"] == "03_xyn_fuyuka-researcher"
        assert len(report["specialist_runs"]) == 2
        assert len(report["qa_runs"]) == 2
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


def test_pipeline_qa_rejection():
    with tempfile.TemporaryDirectory() as td:
        runs_dir = pathlib.Path(td)

        def mock_handler(profile, prompt):
            if profile is None:
                return 0, '{"lead": "05_xyn_kanade-backend", "support": [], "reasoning": "Backend"}\n', ""
            elif profile == "05_xyn_kanade-backend":
                return 0, "Draft kode bermasalah.", ""
            elif profile == "13_xyn_rinne-tester":
                return 0, "Kode tidak aman dan berisiko kebocoran memori.\nVERDICT: FAIL", ""
            return 0, "", ""

        runner = MockRunner(handler=mock_handler)
        pipeline = OrchestrationPipeline(runner=runner, runs_dir=runs_dir)

        report = pipeline.run("Buat service baru")
        assert report["status"] == "NOT_TESTED"
        assert report["error"] == "QA_REJECTED"
        assert "ditolak oleh QA independen" in report["synthesis"]
