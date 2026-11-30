"""No external Hermes calls: deterministic contracts for XYN direct-profile bridge."""
from __future__ import annotations
import hashlib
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
        if profile == b.AUDITOR:
            parsed = json.loads(text)
            text = json.dumps({**parsed, "rationale": "The independent response check is supported by the recorded written evidence."})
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
        self.assertEqual([p for p, _ in runner.calls],
                         [None, "03_xyn_fuyuka-researcher", "xyn-09-ai", "xyn-13-test",
                          "xyn-14-aud", None])
        self.assertEqual(trace["specialists"][0]["qa_profile"], "xyn-14-aud")
        self.assertEqual([receipt["qa_profile"] for receipt in trace["specialists"][0]["qa_reviews"]],
                         ["xyn-09-ai", "xyn-13-test", "xyn-14-aud"])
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
                              ["xyn-21-perf", "xyn-21-perf"] + [b.QA, b.AUDITOR] * 3)
        # Rinne is followed by Reika because Rinne's own review must be independently audited.
        self.assertTrue(all([r["qa_profile"] for r in item["qa_reviews"]][-2:] == [b.QA, b.AUDITOR]
                            for item in trace["specialists"]))
        self.assertEqual(sum(1 for p, _ in runner.calls if p is None), 2)

    def test_rinne_as_lead_reika_reviews(self):
        runner = MockHermes()
        trace = b.run_bridge(runner, "Test plan", manual_lead=b.QA)
        self.assertEqual(trace["specialists"][0]["qa_profile"], b.AUDITOR)
        self.assertEqual(trace["specialists"][0]["qa_reviews"][-1]["qa_profile"], b.AUDITOR)
        self.assertEqual(trace["state"], "PARTIAL_NOT_VERIFIED")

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
            self.assertEqual(cmd, ["C:/stub/hermes.exe", "-p", "03_xyn_fuyuka-researcher",
                                   "chat", "--cli", "-Q", "-t", "search", "--query-file", "-"])
            self.assertEqual(mock.call_args.kwargs["input"][-len('foo "bar" $(danger)'):], 'foo "bar" $(danger)')
            self.assertNotIn('foo "bar" $(danger)', " ".join(cmd))
            self.assertIn("XYN native competency for XYN-03", mock.call_args.kwargs["input"])

    def test_bundle_can_supply_a_selected_reference_to_one_persona(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            bundle = root / ".xyn-resources" / "hermes"
            for persona_id in ("XYN-04", "XYN-13"):
                profile_dir = bundle / persona_id
                profile_dir.mkdir(parents=True)
                (profile_dir / "SKILL.md").write_text(f"Bundled entry {persona_id}", encoding="utf-8")
            reference = bundle / "XYN-04" / "visual-review.md"
            reference_bytes = "Scoped reference contents\r\nSecond line: Miōri\r\n".encode("utf-8")
            reference.write_bytes(reference_bytes)
            (bundle / "XYN-13" / "evidence.md").write_text("Scoped reviewer procedure", encoding="utf-8")
            runner = b.HermesRunner(
                exe="C:/stub/hermes.exe", competency_root=root,
            )
            response = subprocess.CompletedProcess([], 0, "valid text", "")
            with patch.object(b.subprocess, "run", return_value=response) as mock:
                task = "Review a design."
                plan = b.validate_plan({"parallel": False, "specialists": [{
                    "profile": "04_xyn_miori-designer", "objective": "Critique the layout",
                    "competency": "visual-review",
                }]})
                maker = b._one_specialist(runner, task, plan[0])
                maker_command = mock.call_args.args[0]
                self.assertIn("Bundled entry XYN-04", mock.call_args.kwargs["input"])
                self.assertIn(reference_bytes.decode("utf-8"), mock.call_args.kwargs["input"])
                self.assertEqual(maker_command[maker_command.index("-t"):][:2], ["-t", "search"])
                invocation, = maker["competency_invocations"]
                self.assertEqual(invocation["requested_profile"], "04_xyn_miori-designer")
                self.assertEqual(invocation["selection"], "visual-review")
                self.assertEqual(invocation["delivery"], "SUBPROCESS_RETURNED")
                self.assertEqual(invocation["resources"][1], {
                    "path": ".xyn-resources/hermes/XYN-04/visual-review.md",
                    "sha256": hashlib.sha256(reference_bytes).hexdigest(),
                    "byte_count": len(reference_bytes),
                })
                runner.run("Check the review.", profile=b.QA, phase="review")
                self.assertIn("Bundled entry XYN-13", mock.call_args.kwargs["input"])
                self.assertIn("Scoped reviewer procedure", mock.call_args.kwargs["input"])
                self.assertNotIn("Scoped reference contents", mock.call_args.kwargs["input"])

                mock.reset_mock()
                reference.write_text("x" * b.MAX_COMPETENCY, encoding="utf-8")
                with self.assertRaisesRegex(b.BridgeError, "exceeds"):
                    runner.run(task, profile="04_xyn_miori-designer", competency="visual-review")
                reference.unlink()
                with self.assertRaisesRegex(b.BridgeError, "resource not found"):
                    runner.run(task, profile="04_xyn_miori-designer", competency="visual-review")
                mock.assert_not_called()

    def test_routing_rejects_a_path_or_another_personas_competency(self):
        for profile, competency in (("xyn-04-des", "visual-review.md"), ("xyn-03-res", "visual-review")):
            with self.subTest(profile=profile, competency=competency), self.assertRaises(b.BridgeError):
                b.validate_plan({"parallel": False, "specialists": [{
                    "profile": profile, "objective": "Assess the artifact", "competency": competency,
                }]})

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
prompt=sys.stdin.read()
if profile == '03_xyn_fuyuka-researcher':
    print('Samples are different; check response rates and timing.')
elif '-p' in args and 'ARTIFACT EVIDENCE ID: ' in prompt:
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
            env = dict(os.environ, PYTHONPATH=str(FILE.parents[2]))
            proc = subprocess.run(command, capture_output=True, text=True, env=env)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn('XYN_STATUS=COMPLETED', proc.stderr)
            report = list(output.glob('xyn-*.json'))
            self.assertEqual(len(report), 1)
            trace = json.loads(report[0].read_text('utf-8'))
            self.assertFalse(trace['native_delegation'])
            self.assertEqual(trace['specialists'][0]['qa_profile'], 'xyn-14-aud')
            self.assertEqual([r['qa_profile'] for r in trace['specialists'][0]['qa_reviews']],
                             ['xyn-09-ai', 'xyn-13-test', 'xyn-14-aud'])
            self.assertEqual(trace['specialists'][0]['qa_verdict'], 'PASS')
            self.assertEqual([event["phase"] for event in trace["controller"]["competency_invocations"]],
                             ["routing", "reconciliation"])
            self.assertEqual([event["persona"] for event in trace["specialists"][0]["competency_invocations"]],
                             ["XYN-03", "XYN-09", "XYN-13", "XYN-14"])


if __name__ == "__main__":
    unittest.main()

