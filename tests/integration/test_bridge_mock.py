"""No external Hermes calls: deterministic contracts for XYN direct-profile bridge."""
from __future__ import annotations
import importlib.util
import json
import pathlib
import subprocess
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from tests.hermes_support import review_output

FILE = pathlib.Path(__file__).resolve().parents[2] / "integrations" / "hermes" / "plugin" / "xyn-orchestrator" / "xyn_bridge.py"
spec = importlib.util.spec_from_file_location("xyn_bridge", FILE)
b = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(b)


class MockHermes:
    def __init__(self, planner=None, broken=None):
        self.planner = planner
        self.broken = broken or set()
        self.calls = []
        self.lock = threading.Lock()
    def run(self, prompt, profile=None):
        with self.lock:
            self.calls.append((profile, prompt))
        if profile in self.broken:
            raise b.BridgeError("mock subprocess failed")
        if "ARTIFACT EVIDENCE ID: " in prompt:
            text = review_output(prompt)
        elif profile is None and "machine-parsed routing" in prompt:
            text = self.planner or '{"specialists":[{"profile":"03_xyn_fuyuka-researcher","objective":"Assess methodology"}],"parallel":false}'
        elif profile is None:
            text = "Ritsuka: Fuyuka contributed the comparison, Rinne PASS. DIRECT_PROFILE, no native dispatch."
        else:
            text = "The reports need a matched population and sampling design; no reports were read."
        return {"profile": profile or b.CONTROLLER, "mode": "DIRECT_PROFILE" if profile else "CONTROLLER_ONESHOT", "text": text, "seconds": 0.01, "exit_code": 0}


class TestBridge(unittest.TestCase):
    def test_roster(self):
        self.assertEqual(len(b.ROSTER), 20)
        self.assertNotIn(b.CONTROLLER, b.ROSTER)
        self.assertIn(b.QA, b.ROSTER)

    def test_json_strict_and_no_eval(self):
        self.assertEqual(len(b.parse_json_object('{"specialists": [], "parallel": false}')), 2)
        self.assertEqual(len(b.parse_json_object('```json\n{"specialists": [], "parallel": false}\n```')), 2)
        for attack in ('intro\n{"specialists": [], "parallel": false}', '{"specialists": []}\nhello', '__import__("os")'):
            with self.assertRaises(b.BridgeError):
                b.parse_json_object(attack)

    def test_routing_rejects_unknown_controller_and_duplicate(self):
        bad = [
            {"specialists":[{"profile":"01_xyn_ritsuka-orchestrator", "objective":"run"}],"parallel":False},
            {"specialists":[{"profile":"03_xyn_fuyuka-researcher", "objective":"test"}, {"profile":"03_xyn_fuyuka-researcher", "objective":"same"}],"parallel":True},
            {"specialists":[{"profile":"03_xyn_fuyuka-researcher", "objective":"test"}, {"profile":"xyn-03-res", "objective":"same identity"}],"parallel":True},
            {"specialists":[{"profile":["xyn-03-res"], "objective":"x"}],"parallel":False},
            {"specialists":[{"profile":"03_xyn_fuyuka-researcher", "objective":"x"}],"parallel":"yes"},
            {"specialists":[{"profile":"03_xyn_fuyuka-researcher", "objective":"x"}],"parallel":False, "unknown":1},
            {"specialists":[{"profile":"03_xyn_fuyuka-researcher", "objective":"x"}, {"profile":"04_xyn_miori-designer", "objective":"y"}],"parallel":False},
            {"specialists":[{"profile":"03_xyn_fuyuka-researcher", "objective":"x"}]*4,"parallel":True},
        ]
        for x in bad:
            with self.subTest(x=x), self.assertRaises(b.BridgeError):
                b.validate_plan(x)

    def test_qa_verdict_explicit_only(self):
        for verdict in b.VERDICTS:
            self.assertEqual(b.qa_verdict(f"VERDICT: {verdict}\nReasons"), verdict)
        self.assertEqual(b.qa_verdict("Looks like PASS, yes"), "NOT_TESTED")
        self.assertEqual(b.qa_verdict("Verdict: PASS\n"), "PASS")
        self.assertEqual(b.qa_verdict(""), "NOT_TESTED")

    def test_live_flow_mock(self):
        runner = MockHermes()
        trace = b.run_bridge(runner, "Compare the methodology of two sample surveys")
        self.assertEqual(trace["state"], "COMPLETED")
        self.assertFalse(trace["native_delegation"])
        self.assertEqual([p for p, _ in runner.calls], [None, "03_xyn_fuyuka-researcher", "xyn-09-ai", None])
        self.assertEqual(trace["specialists"][0]["qa_verdict"], "PASS")
        self.assertEqual(trace["specialists"][0]["mode"], "DIRECT_PROFILE")

    def test_parallel_three_plus_qa_per_specialist(self):
        planner = json.dumps({"specialists": [
            {"profile":"04_xyn_miori-designer", "objective":"Design review"},
            {"profile":"07_xyn_hibiki-frontend", "objective":"Frontend review"},
            {"profile":"21_xyn_suzune-performance", "objective":"Performance review"},
        ], "parallel":True})
        runner = MockHermes(planner=planner)
        trace = b.run_bridge(runner, "Read-only UX and performance assessment")
        self.assertEqual(trace["state"], "COMPLETED")
        self.assertEqual(len(trace["specialists"]), 3)
        self.assertCountEqual([p for p, prompt in runner.calls if "ARTIFACT EVIDENCE ID: " in prompt],
                              ["xyn-21-perf", "xyn-21-perf", b.QA])
        self.assertEqual(sum(1 for p, _ in runner.calls if p is None), 2)

    def test_rinne_as_lead_reika_reviews(self):
        runner = MockHermes()
        trace = b.run_bridge(runner, "Test plan", manual_lead=b.QA)
        self.assertEqual(trace["specialists"][0]["qa_profile"], b.AUDITOR)
        self.assertEqual(trace["state"], "COMPLETED")

    def test_subprocess_specialist_failed_is_not_claimed(self):
        runner = MockHermes(broken={"03_xyn_fuyuka-researcher"})
        trace = b.run_bridge(runner, "test", manual_lead="03_xyn_fuyuka-researcher")
        self.assertEqual(trace["state"], "PARTIAL_NOT_VERIFIED")
        self.assertEqual(trace["specialists"][0]["mode"], "UNAVAILABLE")
        self.assertFalse(any("ARTIFACT EVIDENCE ID: " in prompt for _, prompt in runner.calls))

    def test_qa_failure_blocks_verification(self):
        runner = MockHermes(broken={"xyn-09-ai"})
        trace = b.run_bridge(runner, "test", manual_lead="03_xyn_fuyuka-researcher")
        self.assertEqual(trace["state"], "PARTIAL_NOT_VERIFIED")
        self.assertEqual(trace["specialists"][0]["qa_verdict"], "NOT_TESTED")

    def test_unknown_evidence_and_limited_pass_block_final_synthesis(self):
        class InvalidReview(MockHermes):
            def __init__(self, verdict):
                super().__init__()
                self.verdict = verdict

            def run(self, prompt, profile=None):
                output = super().run(prompt, profile)
                if "ARTIFACT EVIDENCE ID: " in prompt:
                    review = json.loads(review_output(prompt, self.verdict))
                    if self.verdict == "PASS":
                        review["evidence_ids"] = ["E-unlogged"]
                    output["text"] = json.dumps(review)
                return output

        for verdict in ("PASS", "PASS_WITH_LIMITATIONS"):
            with self.subTest(verdict=verdict):
                runner = InvalidReview(verdict)
                trace = b.run_bridge(runner, "Compare survey methods", manual_lead="xyn-03-res")
                self.assertEqual(trace["state"], "PARTIAL_NOT_VERIFIED")
                self.assertEqual(trace["verification"]["qa_accepted"], 0)
                self.assertFalse(any("EXECUTION TRACE:" in prompt for _, prompt in runner.calls))

    def test_valid_review_cannot_authorize_an_empirical_overclaim(self):
        class Overclaim(MockHermes):
            def run(self, prompt, profile=None):
                output = super().run(prompt, profile)
                if "EXECUTION TRACE:" in prompt:
                    output["text"] = "The result was verified against the raw dataset."
                return output

        trace = b.run_bridge(Overclaim(), "Compare survey methods", manual_lead="xyn-03-res")
        self.assertEqual(trace["verification"]["qa_accepted"], 1)
        self.assertEqual(trace["state"], "PARTIAL_NOT_VERIFIED")
        self.assertTrue(trace["controller"]["overclaim_warnings"])
        self.assertNotIn("raw dataset", trace["controller"]["final"])

    def test_ordinary_chat_remains_direct(self):
        runner = MockHermes(planner='{"kind":"direct","specialists":[],"parallel":false}')
        trace = b.run_bridge(runner, "Halo, apa kabar?")
        self.assertEqual(trace["state"], "COMPLETED")
        self.assertEqual(trace["mode"], "CONTROLLER_DIRECT")
        self.assertEqual(len(trace["specialists"]), 0)
        self.assertEqual([p for p, _ in runner.calls], [None, None])

    def test_routing_failure_blocks_before_dispatch(self):
        runner = MockHermes(planner="Let me route it differently")
        trace = b.run_bridge(runner, "hello")
        self.assertEqual(trace["state"], "BLOCKED")
        self.assertEqual(len(runner.calls), 2)

    def test_limits_and_secrets_not_passed_as_shell(self):
        with self.assertRaises(b.BridgeError):
            b.require_limited("x"*5000, "response", 4200)
        with patch.object(b.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "valid text", "")) as mock:
            runner = b.HermesRunner(exe="C:/stub/hermes.exe")
            result = runner.run('foo "bar" $(danger)', profile="03_xyn_fuyuka-researcher")
            self.assertEqual(result["text"], 'valid text')
            cmd = mock.call_args.args[0]
            self.assertFalse(mock.call_args.kwargs["shell"])
            self.assertEqual(cmd, ["C:/stub/hermes.exe", "-p", "03_xyn_fuyuka-researcher", "-t", "search", "-z", 'foo "bar" $(danger)'])

    def test_local_report_saved_private(self):
        with tempfile.TemporaryDirectory() as d:
            path = b.save_report({"run_id":"abc123", "state":"COMPLETED"}, pathlib.Path(d))
            result = json.loads(path.read_text("utf-8"))
            self.assertEqual(result["state"], "COMPLETED")
            with self.assertRaises(FileExistsError):
                b.save_report({"run_id":"abc123", "state":"BLOCKED"}, pathlib.Path(d))

    def test_end_to_end_fake_executable_and_json_trace(self):
        import os
        import sys
        with tempfile.TemporaryDirectory() as d:
            fake = pathlib.Path(d) / ("hermes-fake.py" if os.name == "nt" else "hermes-fake")
            fake.write_text("""#!/usr/bin/env python3
import json, sys
args=sys.argv[1:]
profile=args[args.index('-p')+1] if '-p' in args else None
prompt=args[args.index('-z')+1]
if profile == '03_xyn_fuyuka-researcher':
    print('Samples are different; check response rates and timing.')
elif profile == '09_xyn_kotoha-ai':
    evidence = next(line.split(': ', 1)[1] for line in prompt.splitlines() if line.startswith('ARTIFACT EVIDENCE ID: '))
    print(json.dumps({'verdict':'PASS', 'evidence_ids':[evidence], 'rationale':'Written evidence is adequate for a hypothetical question.'}))
elif 'machine-parsed routing' in prompt:
    print(json.dumps({'specialists':[{'profile':'03_xyn_fuyuka-researcher','objective':'Compare sample methods'}], 'parallel':False}))
else:
    print('Ritsuka reports Fuyuka comparison and Kotoha QA PASS under DIRECT_PROFILE.')
""", encoding="utf-8")
            command = [sys.executable, str(FILE)]
            if os.name == "nt":
                # Windows cannot execute a shebang file. Only the fixture launch
                # needs adapting; the bridge CLI and child process still run.
                launcher = """
import runpy
import subprocess
import sys

sys.argv = sys.argv[1:]
fixture = sys.argv[sys.argv.index("--hermes") + 1]
run_process = subprocess.run

def run_fixture(command, **kwargs):
    if command[0] == fixture:
        command = [sys.executable, *command]
    return run_process(command, **kwargs)

subprocess.run = run_fixture
runpy.run_path(sys.argv[0], run_name="__main__")
"""
                command = [sys.executable, "-c", launcher, str(FILE)]
            else:
                fake.chmod(0o700)

            output = pathlib.Path(d) / "runs"
            command.extend(["--hermes", str(fake), "--task", "Compare survey methods", "--output-dir", str(output)])
            proc = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn('XYN_STATUS=COMPLETED', proc.stderr)
            report = list(output.glob('xyn-*.json'))
            self.assertEqual(len(report), 1)
            trace = json.loads(report[0].read_text('utf-8'))
            self.assertFalse(trace['native_delegation'])
            self.assertEqual(trace['specialists'][0]['qa_profile'], 'xyn-09-ai')
            self.assertEqual(trace['specialists'][0]['qa_verdict'], 'PASS')


if __name__ == "__main__":
    unittest.main()

