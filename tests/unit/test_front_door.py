"""Exercise the Phase D entry point and dispatch constraints with bounded fake hosts."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from threading import get_ident

import pytest

from core.evidence.ledger import Ledger
from core.orchestration.dispatch import DispatchWave
from core.orchestration.pipeline import OrchestrationPipeline
from core.orchestration.runner import MockRunner
from core.orchestration.watchdog import ChildWatchdog, Observation
from core.routing.front_door import Tier, parse_invocation, select_tier
from core.routing.roster import HANDLE_TO_ID, normalize_profile_id


def test_generated_registry_aliases_resolve_exactly():
    path = Path(__file__).resolve().parents[2] / "personas" / "registry.json"
    registry = json.loads(path.read_text(encoding="utf-8"))
    assert len(registry) == 21
    for row in registry:
        handle = row["handle"]
        legacy_id = f"{row['id'].lower()}-{row['code']}"
        assert row["profile"] in row["legacy_aliases"]
        assert legacy_id in row["legacy_aliases"]
        for identifier in (handle, row["id"], *row["legacy_aliases"]):
            assert normalize_profile_id(identifier) == legacy_id, identifier
    assert normalize_profile_id("kan") is None
    assert normalize_profile_id("1") is None


@pytest.mark.parametrize(("command", "tier"), [
    ("xyn fix a typo in the heading", Tier.PATCH),
    ("xyn add a new endpoint", Tier.FEATURE),
    ("xyn deploy a breaking change", Tier.RELEASE),
    ("xyn --tier TIER_2_FEATURE @kanade fix a typo", Tier.FEATURE),
])
def test_governance_tiers_and_override(command, tier):
    assert select_tier(parse_invocation(command)) is tier


@pytest.mark.parametrize("command", [
    "xyn",
    "xyn @kanade",
    "xyn @XYN-05 do this",
    "xyn @xyn-05-be do this",
    "xyn @ritsuka do this",
    "xyn --tier no do this",
    "xyn --tier TIER_2_FEATURE status",
])
def test_invalid_invocation_fails_before_dispatch(command):
    with pytest.raises(ValueError):
        parse_invocation(command)


@pytest.mark.parametrize("command", [
    "xyn --tier TIER_1_PATCH @kanade fix a typo",
    "xyn fix a typo",
])
def test_tier_is_announced_before_first_specialist_dispatch(tmp_path, command, governed_workspace, governed_pass):
    actions = []

    def handler(profile, prompt):
        actions.append(profile if profile else "controller")
        if "Available Specialists:" in prompt:
            assert "- kanade:" in prompt
            assert "05_xyn_kanade-backend" not in prompt
            return 0, '{"lead":"kanade","support":[],"reasoning":"locally scoped fix"}', ""
        if "Ledger evidence_id:" in prompt:
            return governed_pass(prompt)
        return 0, "Local text correction.", ""

    runner = MockRunner(handler)
    pipeline = OrchestrationPipeline(runner, tmp_path, workspace=governed_workspace, announce=actions.append)
    report = pipeline.run(command)
    assert report["status"] == "SUCCESS"
    assert report["routing"]["tier"] == Tier.PATCH.value
    assert actions.index("Ritsuka · TIER_1_PATCH") < actions.index(HANDLE_TO_ID["kanade"])
    assert "Spesialis: kanade | QA: tamaki" in report["synthesis"]
    assert ("controller" == actions[0]) is ("@kanade" not in command)


def test_explicit_task_dispatch_serializes_shared_workspace_writers(tmp_path, governed_workspace, governed_pass):
    lead, support = (HANDLE_TO_ID[name] for name in ("kanade", "tamaki"))
    caller = get_ident()
    dispatches = []

    def handler(profile, prompt):
        if profile is None and not dispatches:
            return 0, json.dumps({"lead": lead, "support": [support], "reasoning": "Two domains"}), ""
        if "Ledger evidence_id:" in prompt:
            return governed_pass(prompt)
        if profile in (lead, support):
            assert get_ident() == caller
            assert "serializes these assignments in the shared workspace" in prompt
            dispatches.append(profile)
            return 0, "Scoped edits finished before the assignment returned.", ""
        return 0, "The edits passed independent review.", ""

    pipeline = OrchestrationPipeline(MockRunner(handler), tmp_path, workspace=governed_workspace)
    report = pipeline.run("xyn update backend and schema fixtures")
    assert report["status"] == "SUCCESS"
    assert report["routing"]["dispatch"] == "SERIAL_SHARED_WORKSPACE"
    assert dispatches == [lead, support]


def test_dispatch_shared_capacity_and_one_child_per_specialist():
    maker, support, third = (HANDLE_TO_ID[name] for name in ("kanade", "miori", "tamaki"))
    helper = HANDLE_TO_ID["hibiki"]
    wave = DispatchWave(maker, [support, third])
    with pytest.raises(ValueError, match="support slots"):
        wave.claim_assistant(maker, helper)
    wave.complete_specialist(third)
    wave.claim_assistant(maker, helper)
    with pytest.raises(ValueError, match="support slots"):
        wave.claim_assistant(support, HANDLE_TO_ID["reika"])
    with pytest.raises(ValueError, match="depth one"):
        wave.claim_assistant(helper, HANDLE_TO_ID["reika"])
    wave.release_assistant(maker)
    with pytest.raises(ValueError, match="already used"):
        wave.claim_assistant(maker, HANDLE_TO_ID["reika"])
    wave.claim_assistant(support, helper)
    wave.complete_specialist(maker)
    wave.release_assistant(support)


@pytest.mark.parametrize(("dispatch_raises", "child_status"), [(False, "COMPLETED"), (True, "ERROR")])
def test_assistant_contributor_cannot_check_and_status_uses_evidence(
    tmp_path, dispatch_raises, child_status, governed_workspace, governed_pass,
):
    parent = HANDLE_TO_ID["kanade"]
    helper = HANDLE_TO_ID["rinne"]
    reviewer = HANDLE_TO_ID["tamaki"]
    events = []

    def handler(profile, prompt):
        events.append(profile)
        if profile == parent and "Return your deliverable" not in prompt:
            return 0, '{"assistant":"rinne","task":"Check fixture assumptions"}', ""
        if "Ledger evidence_id:" in prompt:
            return governed_pass(prompt)
        return 0, "A focused delivery reflecting the fixture observations.", ""

    def dispatch(profile, prompt):
        events.append(profile)
        assert profile == helper and "depth-two assistant" in prompt
        if dispatch_raises:
            (tmp_path / "child-edit.txt").write_text("partial edit", encoding="utf-8")
            raise OSError("Dispatcher failed after writing")
        return 0, "fixture observation", ""

    pipeline = OrchestrationPipeline(
        MockRunner(handler), tmp_path, workspace=governed_workspace, assistant_dispatch=dispatch,
    )
    report = pipeline.run("xyn --tier TIER_1_PATCH @kanade probe fixture assumptions")
    assert report["status"] == "SUCCESS"
    assert events == [
        parent, helper, parent, reviewer, HANDLE_TO_ID["rinne"], HANDLE_TO_ID["yuzuki"], None,
    ]
    assert report["qa_runs"][0]["reviewer"] == reviewer
    assert report["specialist_runs"][0]["assistant"]["depth"] == 2

    prior_run_paths = list(tmp_path.glob("xyn-*.json"))
    status = pipeline.run("xyn status")
    summary = status["runs"][0]
    assert summary["evidence_id"] == report["evidence_id"]
    assert summary["specialists"] == ["kanade"]
    assert summary["assistants"] == [{"profile": "rinne", "status": child_status}]
    assert summary["gates"] == [{"checker":"tamaki","verdict":"PASS","open":False}]
    assert status["child_telemetry"] == "UNAVAILABLE"
    assert list(tmp_path.glob("xyn-*.json")) == prior_run_paths
    assert events == [
        parent, helper, parent, reviewer, HANDLE_TO_ID["rinne"], HANDLE_TO_ID["yuzuki"], None,
    ]


def test_missing_host_dispatcher_declines_assistant(tmp_path, governed_workspace, governed_pass):
    parent = HANDLE_TO_ID["kanade"]

    def handler(profile, prompt):
        if profile == parent:
            if "declined" in prompt:
                return 0, "I examined the fixture directly.", ""
            return 0, '{"assistant":"hibiki","task":"Inspect fixture"}', ""
        if "Ledger evidence_id:" in prompt:
            return governed_pass(prompt)
        return 0, "The expected fixture assumptions were all addressed.", ""

    runner = MockRunner(handler)
    report = OrchestrationPipeline(runner, tmp_path, workspace=governed_workspace).run("xyn @kanade inspect fixture")
    assert report["routing"]["assistant_dispatch"] == "UNAVAILABLE"
    assert report["specialist_runs"][0]["assistant"]["status"] == "DENIED"
    assert HANDLE_TO_ID["hibiki"] not in [call["profile"] for call in runner.calls]


@pytest.mark.parametrize("maker", [None, "rinne"])
def test_review_reads_current_diff_and_requires_makers_for_verification(tmp_path, maker, governed_pass):
    workspace = tmp_path / "workspace"
    workspace.mkdir()

    def git(*args):
        subprocess.run(
            ["git", *args], cwd=workspace, check=True, capture_output=True,
        )

    git("init", "-q")
    tracked = workspace / "example.txt"
    excluded = workspace / "credentials-fixture.txt"
    tracked.write_text("before\n", encoding="utf-8")
    excluded.write_text("before\n", encoding="utf-8")
    git("add", "example.txt", "credentials-fixture.txt")
    git("-c", "user.name=XYN Test", "-c", "user.email=xyn-test@example.invalid", "commit", "-qm", "fixture")
    tracked.write_text("after\n", encoding="utf-8")
    excluded.write_text("excluded sentinel\n", encoding="utf-8")
    (workspace / "new.txt").write_text("untracked sentinel\n", encoding="utf-8")

    def handler(profile, prompt):
        if "administrative admission" in prompt:
            return governed_pass(prompt)
        assert profile == HANDLE_TO_ID["reika" if maker else "rinne"]
        assert "+after" in prompt
        assert "excluded sentinel" not in prompt
        assert "untracked sentinel" not in prompt
        if maker:
            return governed_pass(prompt)
        return 0, "The tracked line changed from before to after.\nVERDICT: PASS", ""

    runner = MockRunner(handler)
    pipeline = OrchestrationPipeline(runner, tmp_path / "reports", workspace=workspace)
    report = pipeline.run("xyn review", review_makers=(maker,)) if maker else pipeline.run("xyn review")
    assert len(runner.calls) == (3 if maker else 1)
    assert "untracked" in report["synthesis"]
    review = report["qa_runs"][0]
    if maker:
        assert report["status"] == "SUCCESS"
        assert review["reviewer"] == HANDLE_TO_ID["reika"]
        assert review["is_approved"]
    else:
        assert report["status"] == "NEEDS_HUMAN"
        assert report["error"] == "REVIEW_MAKER_PROVENANCE_REQUIRED"
        assert review["reviewer"] is None
        assert review["prepared_by"] == HANDLE_TO_ID["rinne"]
        assert review["final_verdict"] == "NOT_TESTED"
        assert not review["is_approved"]
        assert review["advisory_findings"] == "The tracked line changed from before to after."
        assert pipeline.run("xyn status")["runs"][0]["gates"] == [
            {"checker": None, "verdict": "NOT_TESTED", "open": True},
        ]


def test_watchdog_probes_exact_child_and_logs_cancellation(tmp_path):
    ledger = Ledger(tmp_path / "ledger.sqlite")
    watchdog = ChildWatchdog(ledger)
    cancelled = []

    def sample(at, size=10, children=False, **outcome):
        return Observation(at, True, output_bytes=size, active_children=children, **outcome)

    try:
        for second in range(0, 151, 30):
            state = watchdog.observe("task-a", "child-a", sample(second, children=None))
        assert state == "RUNNING"
        with pytest.raises(ValueError, match="stall evidence"):
            watchdog.cancel("child-a", "host looks quiet", observe_exact_run=lambda _: sample(155),
                            cancel_exact_run=cancelled.append)
        for second in range(180, 301, 30):
            state = watchdog.observe("task-a", "child-a", sample(second))
        assert state == "STALLED"

        def changed(run_id):
            assert run_id == "child-a"
            return sample(305, size=11)

        with pytest.raises(ValueError, match="stall evidence"):
            watchdog.cancel("child-a", "old idle samples", observe_exact_run=changed,
                            cancel_exact_run=cancelled.append)
        assert not cancelled
        assert watchdog.status()[0]["state"] == "IN_PROGRESS"
        for second in range(335, 426, 30):
            state = watchdog.observe("task-a", "child-a", sample(second, size=11))
        assert state == "STALLED"
        watchdog.cancel("child-a", "repeated inactivity after probe",
                        observe_exact_run=lambda _: sample(430, size=11),
                        cancel_exact_run=cancelled.append)
        assert cancelled == ["child-a"]
        assert [event["event"] for event in ledger.list_events("task-a")][-2:] == [
            "CHILD_CANCEL_REQUESTED", "CHILD_CANCELLED",
        ]
        assert watchdog.observe("task-b", "child-b", sample(430, exit_code=1)) == "ERROR"
        pipeline = OrchestrationPipeline(MockRunner(), tmp_path, watchdog=watchdog)
        assert [item["state"] for item in pipeline.run("xyn status")["child_runs"]] == ["STALLED", "ERROR"]
    finally:
        ledger.close()
