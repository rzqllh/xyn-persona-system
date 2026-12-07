"""Dispatch evidence gate: synthetic traces must pass; unsupported claims must fail closed."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
W27 = ROOT / "build" / "w27-codex-native" / "reading-room-handoff"
W23_EVENTS = ROOT / "build" / "w23-codex-protocol" / "NATIVE-V2-W23.events.json"
W23_SESSIONS = Path("C:/Users/Hafizh Rizqullah/.codex") / "sessions"
PARENT = "01a229d2-3ba7-7703-aba0-0116f1880341"
YUKARI = "02_xyn_yukari-requirements"
RINNE = "13_xyn_rinne-tester"


def _command(path: str, output: str = "file contents\n") -> dict:
    return {"type": "item.completed", "item": {
        "id": "c", "type": "command_execution", "command": f"Get-Content {path}",
        "aggregated_output": output, "exit_code": 0, "status": "completed",
    }}


def _spawn() -> dict:
    return {"type": "item.completed", "item": {
        "id": "s", "type": "collab_tool_call", "tool": "spawn_agent", "status": "completed",
        "sender_thread_id": PARENT, "receiver_thread_ids": [],
    }}


def _wait() -> dict:
    return {"type": "item.completed", "item": {
        "id": "w", "type": "collab_tool_call", "tool": "wait", "status": "completed",
        "sender_thread_id": PARENT, "receiver_thread_ids": [],
    }}


class Fixture:
    def __init__(self, base: Path, role: str, thread_id: str):
        self.role, self.thread_id = role, thread_id
        skills = f"personas/{role}/competencies/SKILL.md"
        rollouts = base / "sessions"
        rollouts.mkdir(exist_ok=True)
        self.rollout = rollouts / f"rollout-{thread_id}.jsonl"
        self.rollout.write_text(json.dumps({"type": "thread.started", "thread_id": thread_id}) + "\n" + json.dumps({"type": "item.completed", "item": {"id": "c", "type": "command_execution", "command": f"Get-Content {skills}", "aggregated_output": "# persona competency\n", "exit_code": 0, "status": "completed"}}) + "\n", encoding="utf-8")
        self.digest = hashlib.sha256(self.rollout.read_bytes()).hexdigest()

    def child(self) -> dict:
        return {"thread_id": self.thread_id, "thread_role": self.role, "source": {
            "base": "codex_home_sessions", "relative_path": f"sessions/{self.rollout.name}", "sha256": self.digest,
        }, "completed_turn": {"body": "| ID | verdict |\n|---|---|\n| AC-1 | PASS |", "body_sha256": "0" * 64}}


class DispatchGateTests(unittest.TestCase):
    def invoke(self, ledger: Path, *phases: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", str(ROOT / "xyn.py"), "verify-dispatch", str(ledger), *[part for phase in phases for part in ("--phase", phase)]],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )

    def run_ledger(self, base: Path, parent_events: list[dict], children: list[Fixture], claim: str = "NATIVE", qa=None) -> Path:
        trace = base / "parent.jsonl"
        trace.write_text("".join(json.dumps(event) + "\n" for event in [{"type": "thread.started", "thread_id": PARENT}, *parent_events]), encoding="utf-8")
        script = base / "bound.txt"
        script.write_text("bound\n", encoding="utf-8")
        run = {"claim": claim, "run": {"parent_thread_id": PARENT, "trace": str(trace), "files": {"scripts": [str(script)]}}, "children": [child.child() for child in children]}
        if qa is not None:
            run["qa"] = qa
        ledger = base / "run-ledger.json"
        ledger.write_text(json.dumps({"schema": 1, "results": {"case": run}}), encoding="utf-8")
        return ledger

    def verify_with_phase(self, run_ledger: Path, **phase) -> dict:
        phase.setdefault("allow", [YUKARI, RINNE])
        document = run_ledger.parent / "ledger.json"
        document.write_text(json.dumps({"schema": 1, "phases": {"w29": {"manual": {}, "ledgers": [run_ledger.name], **phase}}}), encoding="utf-8")
        result = self.invoke(document, "w29")
        return {"exit": result.returncode, **json.loads(result.stdout)}

    def test_bound_specialist_with_independent_review_passes(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            yukari, rinne = Fixture(base, YUKARI, "01a227d3-116e-7902-8d51-7230248012a2"), Fixture(base, RINNE, "01a227d4-0d53-7e93-a108-830009dfbc20")
            qa = {"claim": "PASS_WITH_LIMITATIONS", "maker": "yukari", "reviewer_thread": rinne.child()}
            run = self.run_ledger(base, [{"type": "item.completed", "item": {"type": "command_execution", "command": f"Get-Content {base / 'bound.txt'}", "aggregated_output": "bound\n", "exit_code": 0, "status": "completed"}}, _spawn()], [yukari], qa=qa)
            output = self.verify_with_phase(run)
            self.assertEqual(output["exit"], 0, output)
            self.assertEqual(output["verdict"], "PASS_WITH_LIMITATIONS")

    def test_made_up_verdict_without_spawn_is_blocked(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            run = self.run_ledger(base, [_wait(), _wait()], [])
            output = self.verify_with_phase(run)
            self.assertEqual(output["exit"], 1)
            self.assertEqual(output["verdict"], "FAIL")
            self.assertIn("no completed spawn_agent", output["results"][0]["reasons"][0])

    def test_child_with_wrong_competency_is_blocked(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            fake = Fixture(base, YUKARI, "01a227d3-116e-7902-8d51-7230248012a2")
            fake.rollout.write_text(json.dumps({"type": "thread.started", "thread_id": fake.thread_id}) + "\n", encoding="utf-8")
            fake.digest = hashlib.sha256(fake.rollout.read_bytes()).hexdigest()
            run = self.run_ledger(base, [_spawn()], [fake])
            output = self.verify_with_phase(run)
            self.assertEqual(output["exit"], 1)
            self.assertIn("no completed read", output["results"][0]["reasons"][0])

    def test_reviewer_must_differ_from_maker(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            yukari = Fixture(base, YUKARI, "01a227d3-116e-7902-8d51-7230248012a2")
            qa = {"claim": "PASS", "maker": "yukari", "reviewer_thread": yukari.child()}
            run = self.run_ledger(base, [{"type": "item.completed", "item": {"type": "command_execution", "command": f"Get-Content {base / 'bound.txt'}", "aggregated_output": "bound\n", "exit_code": 0, "status": "completed"}}, _spawn()], [yukari], qa=qa)
            output = self.verify_with_phase(run)
            self.assertEqual(output["exit"], 1)
            self.assertIn("canonical reviewer", output["results"][0]["reasons"][0])

    def test_negative_claim_is_contradicted_by_a_recorded_spawn(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            yukari = Fixture(base, YUKARI, "01a227d3-116e-7902-8d51-7230248012a2")
            run = self.run_ledger(base, [_spawn()], [yukari], claim="NOT_DISPATCHED")
            output = self.verify_with_phase(run)
            self.assertEqual(output["exit"], 1)
            self.assertIn("contradicted by a recorded spawn_agent", output["results"][0]["reasons"][0])

    def test_unauthorized_persona_for_phase_is_blocked(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            mayu = Fixture(base, "12_xyn_mayu-debugger", "01a227d5-116e-7902-8d51-7230248012a2")
            run = self.run_ledger(base, [_spawn()], [mayu])
            output = self.verify_with_phase(run)
            self.assertEqual(output["exit"], 1)
            self.assertIn("not authorized", output["results"][0]["reasons"][0])

    def test_codex_0173_session_meta_and_call_id_linked_outputs_pass_and_fail_closed(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            sessions = base / "sessions"
            sessions.mkdir()
            script = base / "verify.py"
            script.write_text("print('ok')\n", encoding="utf-8")

            def write_0173_child(role: str, thread_id: str, extra_cmd: str | None = None) -> dict:
                rollout = sessions / f"rollout-{thread_id}.jsonl"
                events = [
                    {"type": "session_meta", "payload": {"id": thread_id, "agent_role": role}},
                    {"type": "response_item", "payload": {"type": "custom_tool_call", "call_id": "call_skill", "input": f"Get-Content 'personas/{role}/competencies/SKILL.md'"}},
                    {"type": "response_item", "payload": {"type": "custom_tool_call_output", "call_id": "call_skill", "output": [{"type": "input_text", "text": "# skill content\n"}]}},
                ]
                if extra_cmd:
                    events.extend([
                        {"type": "response_item", "payload": {"type": "custom_tool_call", "call_id": "call_script", "input": extra_cmd}},
                        {"type": "response_item", "payload": {"type": "custom_tool_call_output", "call_id": "call_script", "output": [{"type": "input_text", "text": "ok\n"}]}},
                    ])
                rollout.write_text("".join(json.dumps(e) + "\n" for e in events), encoding="utf-8")
                return {
                    "thread_id": thread_id,
                    "thread_role": role,
                    "source": {"base": "codex_home_sessions", "relative_path": f"sessions/{rollout.name}", "sha256": hashlib.sha256(rollout.read_bytes()).hexdigest()},
                    "completed_turn": {"body": "| Criterion | Result |\n|---|---|\n| QA | PASS |", "body_sha256": "0" * 64},
                }

            yukari = write_0173_child(YUKARI, "01a24e56-f9b7-7612-930c-5bc477d49b9f", f"python {script}")
            rinne = write_0173_child(RINNE, "01a24e5a-4b5d-79d1-be90-857d47c67cd9")

            parent_trace = base / "parent-rollout.jsonl"
            parent_events = [
                {"type": "session_meta", "payload": {"id": PARENT}},
                {"type": "response_item", "payload": {"type": "function_call", "name": "spawn_agent", "call_id": "call_sp1", "arguments": "{}"}},
                {"type": "response_item", "payload": {"type": "function_call_output", "call_id": "call_sp1", "output": "{\"task_name\":\"/root/yukari\"}"}},
            ]
            parent_trace.write_text("".join(json.dumps(e) + "\n" for e in parent_events), encoding="utf-8")

            run_ledger = base / "run-ledger.json"
            run_ledger.write_text(json.dumps({"schema": 1, "results": {"case": {
                "claim": "NATIVE",
                "run": {"parent_thread_id": PARENT, "trace": str(parent_trace), "files": {"scripts": [str(script)]}},
                "children": [yukari],
                "qa": {"claim": "PASS", "maker": YUKARI, "reviewer_thread": rinne},
            }}}), encoding="utf-8")
            output = self.verify_with_phase(run_ledger)
            self.assertEqual(output["exit"], 0, output)
            self.assertEqual(output["verdict"], "PASS")

            # Child rollout impersonating parent must fail closed ("different parent thread")
            bad_ledger = base / "bad-run-ledger.json"
            bad_ledger.write_text(json.dumps({"schema": 1, "results": {"case": {
                "claim": "NATIVE",
                "run": {"parent_thread_id": PARENT, "trace": str(sessions / f"rollout-{yukari['thread_id']}.jsonl")},
                "children": [yukari],
            }}}), encoding="utf-8")
            bad_out = self.verify_with_phase(bad_ledger)
            self.assertEqual(bad_out["exit"], 1)
            self.assertIn("different parent thread", bad_out["results"][0]["reasons"][0])


class W27EvidenceTests(unittest.TestCase):
    @unittest.skipUnless(W27.joinpath("trace.jsonl").is_file(), "W27 evidence is not in this checkout")
    def test_exit_zero_document_run_is_not_a_dispatch(self):
        with tempfile.TemporaryDirectory() as temporary:
            run = {"claim": "NATIVE", "run": {"parent_thread_id": "01a229d2-3ba7-7703-aba0-0116f1880341", "trace": str(W27 / "trace.jsonl"), "files": {"scripts": [str(W27 / "controller-output.txt")]}}, "children": []}
            (Path(temporary) / "run-ledger.json").write_text(json.dumps({"schema": 1, "results": {"w27": run}}), encoding="utf-8")
            (Path(temporary) / "ledger.json").write_text(json.dumps({"schema": 1, "phases": {"w31": {"allow": [], "ledgers": ["run-ledger.json"], "manual": {}}}}), encoding="utf-8")
            result = subprocess.run([sys.executable, "-B", str(ROOT / "xyn.py"), "verify-dispatch", str(Path(temporary) / "ledger.json"), "--phase", "w31"], cwd=ROOT, capture_output=True, text=True, check=False)
            output = json.loads(result.stdout)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(output["results"][0]["status"], "BLOCKED")
            self.assertEqual(output["results"][0]["reasons"], ["run.trace has no completed spawn_agent call by the parent thread."])


class W23ReplayTests(unittest.TestCase):
    @unittest.skipUnless(W23_EVENTS.is_file(), "W23 evidence is not in this checkout")
    def test_w23_metadata_is_not_a_dispatch_without_its_parent_trace(self):
        events = json.loads(W23_EVENTS.read_text(encoding="utf-8"))["persistent_run"]["children"]
        present = {name: data for name, data in events.items() if (W23_SESSIONS / data["source"]["relative_path"].removeprefix("sessions/")).is_file()}
        if not present:
            self.skipTest(f"No W23 child rollout is present under {W23_SESSIONS}")
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            rollouts = base / "sessions"
            rollouts.mkdir()
            children = []
            for data in present.values():
                source = W23_SESSIONS / data["source"]["relative_path"].removeprefix("sessions/")
                (rollouts / source.name).write_bytes(source.read_bytes())
                children.append({"thread_id": data["thread_id"], "thread_role": data["thread_role"], "source": {"base": "codex_home_sessions", "relative_path": f"sessions/{source.name}", "sha256": hashlib.sha256(source.read_bytes()).hexdigest()}})
            parent_id = events[next(iter(events))]["parent_thread_id"]
            for claim, trace in (("NATIVE", None), ("NOT_DISPATCHED", str(W27 / "trace.jsonl"))):
                if claim == "NATIVE":
                    run = {"claim": claim, "run": {"parent_thread_id": parent_id, "trace": None}, "children": children}
                else:
                    run = {"claim": claim, "run": {"parent_thread_id": parent_id, "trace": trace}, "children": children}
                (base / "run-ledger.json").write_text(json.dumps({"schema": 1, "results": {"w23": run}}), encoding="utf-8")
                (base / "ledger.json").write_text(json.dumps({"schema": 1, "phases": {"w29": {"allow": [], "ledgers": ["run-ledger.json"], "manual": {}}}}), encoding="utf-8")
                result = subprocess.run([sys.executable, "-B", str(ROOT / "xyn.py"), "verify-dispatch", str(base / "ledger.json"), "--phase", "w29"], cwd=ROOT, capture_output=True, text=True, check=False)
                output = json.loads(result.stdout)
                self.assertEqual(result.returncode, 1, output)
                self.assertEqual(output["results"][0]["status"], "BLOCKED", output)
            self.assertIn("different parent thread", json.loads(subprocess.run([sys.executable, "-B", str(ROOT / "xyn.py"), "verify-dispatch", str(base / "ledger.json"), "--phase", "w29"], cwd=ROOT, capture_output=True, text=True, check=False).stdout)["results"][0]["reasons"][0])
            self.assertGreater(len(present), 0)


if __name__ == "__main__":
    unittest.main()
