"""Targeted regressions for v0.3.4: natural Telegram response and conservative QA recovery."""
from __future__ import annotations
import importlib.util
import json
import os
import pathlib
import tempfile
import unittest
from unittest.mock import patch

from tests.hermes_support import review_output

ROOT = pathlib.Path(__file__).resolve().parents[2]
BRIDGE = ROOT / 'integrations' / 'hermes' / 'plugin' / 'xyn-orchestrator' / 'xyn_bridge.py'
spec = importlib.util.spec_from_file_location('xyn_recovery_bridge', BRIDGE)
bridge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bridge)

class MockReviewer:
    def __init__(self, outputs):
        self.outputs = outputs
        self.profiles = []
    def run(self, prompt, profile=None):
        self.profiles.append(profile)
        if profile in ('xyn-09-ai', 'xyn-03-res'):
            response = self.outputs.pop(0)
            return {'text': response(prompt) if callable(response) else response, 'seconds': 0.01}
        if profile is None and 'machine-parsed routing' in prompt:
            return {'text': json.dumps({'specialists':[{'profile':'03_xyn_fuyuka-researcher','objective':'Compare hypothetical survey methods'}], 'parallel':False}), 'seconds':0.01}
        if profile is not None and 'ARTIFACT EVIDENCE ID: ' in prompt:
            return {'text': review_output(prompt), 'seconds': 0.01}
        if profile is None:
            return {'text':'With comparable design, the larger sample has less sampling variance, but not necessarily less bias.', 'seconds':0.01}
        return {'text':'Under simple random sampling, the standard error decreases as 1/sqrt(n). It cannot establish reliability without the methods.', 'seconds':0.01}


class TestQARecovery(unittest.TestCase):
    def test_verdict_parses_markdown_without_guessing_from_prose(self):
        for raw, verdict in [
            ('**VERDICT: PASS_WITH_LIMITATIONS**\nReason', 'PASS_WITH_LIMITATIONS'),
            ('```text\nVERDICT: FAIL\nExplanation', 'FAIL'),
            ('- Verdict: BLOCKED\nReason', 'BLOCKED'),
            ('# VONIS: NOT_TESTED\nReason', 'NOT_TESTED'),
            ('Verdict: PASS\nValid', 'PASS'),
        ]:
            with self.subTest(raw=raw):
                self.assertEqual(bridge.explicit_qa_verdict(raw), verdict)
        for raw in ['This looks like a PASS', 'Fuyuka writes: VERDICT: PASS', 'Evidence: PASS', '']:
            with self.subTest(raw=raw):
                self.assertIsNone(bridge.explicit_qa_verdict(raw))

    def test_json_fence_pass_without_second_review(self):
        def fenced(prompt):
            fence = chr(96) * 3
            return f"{fence}json\n{review_output(prompt)}\n{fence}"
        runner = MockReviewer([fenced])
        trace=bridge.run_bridge(runner, 'Compare two hypothetical surveys')
        self.assertEqual(trace['state'], 'COMPLETED')
        self.assertEqual(trace['specialists'][0]['qa_verdict'], 'PASS')
        self.assertEqual(runner.profiles.count('xyn-09-ai'), 1)

    def test_bad_format_gets_one_clarification(self):
        runner=MockReviewer(['Assessment: the reasoning is conditional and useful, with stated limitations.', review_output])
        trace=bridge.run_bridge(runner, 'Compare two hypothetical surveys')
        self.assertEqual(trace['state'], 'COMPLETED')
        self.assertEqual(trace['specialists'][0]['qa_verdict'], 'PASS')
        self.assertTrue(trace['specialists'][0]['qa_format_clarification_attempted'])
        self.assertEqual(runner.profiles.count('xyn-09-ai'), 2)

    def test_real_fail_not_retried_or_upgraded(self):
        runner=MockReviewer(['VERDICT: FAIL\nThe formula is incorrect.'])
        trace=bridge.run_bridge(runner, 'Compare two hypothetical surveys')
        self.assertEqual(trace['state'], 'PARTIAL_NOT_VERIFIED')
        self.assertEqual(runner.profiles.count('xyn-09-ai'), 1)
        self.assertEqual(trace['specialists'][0]['qa_verdict'], 'FAIL')

    def test_real_not_tested_not_retried_or_upgraded(self):
        runner=MockReviewer(['VERDICT: NOT_TESTED\nThe reviewed output was insufficient.'])
        trace=bridge.run_bridge(runner, 'Compare two hypothetical surveys')
        self.assertEqual(trace['state'], 'PARTIAL_NOT_VERIFIED')
        self.assertEqual(runner.profiles.count('xyn-09-ai'), 1)
        self.assertEqual(trace['specialists'][0]['qa_verdict'], 'NOT_TESTED')

    def test_revised_substantive_fail_requires_new_artifact_and_new_qa(self):
        class Revision(MockReviewer):
            author_calls = 0
            def run(self, prompt, profile=None):
                if profile == '03_xyn_fuyuka-researcher':
                    self.profiles.append(profile)
                    self.author_calls += 1
                    if self.author_calls == 1:
                        return {'text':'The bigger sample always eliminates bias.', 'seconds':0.01}
                    return {'text':'Larger sample lowers random error only; it cannot eliminate selection bias.', 'seconds':0.01}
                return super().run(prompt, profile)
        runner=Revision([lambda prompt: review_output(prompt, 'FAIL', 'Claim about selection bias is false.'),
                         review_output])
        trace=bridge.run_bridge(runner, 'Compare survey designs')
        self.assertEqual(trace['state'], 'COMPLETED')
        item=trace['specialists'][0]
        self.assertEqual(item['qa_verdict'], 'PASS')
        self.assertTrue(item['revision_attempted'])
        self.assertEqual(item['revision_history'][0]['qa_verdict'], 'FAIL')
        self.assertEqual(runner.profiles.count('xyn-09-ai'), 2)

    def test_revised_claim_still_rejected_and_no_fake_pass(self):
        class Revision(MockReviewer):
            author_calls = 0
            def run(self, prompt, profile=None):
                if profile == '03_xyn_fuyuka-researcher':
                    self.profiles.append(profile)
                    self.author_calls += 1
                    return {'text':'draft-1' if self.author_calls == 1 else 'draft-2', 'seconds':0.01}
                return super().run(prompt, profile)
        runner=Revision([lambda prompt: review_output(prompt, 'FAIL', 'Unjustified numeric claim.'),
                         lambda prompt: review_output(prompt, 'FAIL', 'Same problem in the new draft.')])
        trace=bridge.run_bridge(runner, 'Compare survey designs')
        self.assertEqual(trace['state'], 'PARTIAL_NOT_VERIFIED')
        self.assertEqual(trace['specialists'][0]['qa_verdict'], 'FAIL')
        self.assertEqual(runner.profiles.count('xyn-09-ai'), 2)

    def test_two_malformed_answers_stay_unverified(self):
        runner=MockReviewer(['A readable report with no explicit verdict.', 'Still no explicit decision.'])
        trace=bridge.run_bridge(runner, 'Compare two hypothetical surveys')
        self.assertEqual(trace['state'], 'PARTIAL_NOT_VERIFIED')
        item=trace['specialists'][0]
        self.assertFalse(item['qa_format_valid'])
        self.assertEqual(runner.profiles.count('xyn-09-ai'), 2)

    def test_controller_subprocess_uses_existing_main_so_ritsuka_profile_is_not_invented(self):
        import subprocess
        with patch.object(bridge.subprocess, 'run', return_value=subprocess.CompletedProcess([],0,'OK','')) as mock:
            runner=bridge.HermesRunner(exe='C:/fake/hermes.exe')
            runner.run('What is the plan?')
        cmd=mock.call_args.args[0]
        self.assertEqual(cmd[:6], ['C:/fake/hermes.exe','chat','--cli','-Q','-t','search'])
        self.assertNotIn('01_xyn_ritsuka-orchestrator', cmd[:4])


class TestOwnerChat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import sys, types
        pkg=types.ModuleType('xyn_ux_pkg');pkg.__path__=[str(ROOT/'integrations'/'hermes'/'plugin')]
        sys.modules['xyn_ux_pkg']=pkg
        spec=importlib.util.spec_from_file_location('xyn_ux_pkg.plugin', ROOT/'integrations'/'hermes'/'plugin'/'xyn-orchestrator'/'__init__.py', submodule_search_locations=[str(ROOT/'integrations'/'hermes'/'plugin'/'xyn-orchestrator')])
        cls.p=importlib.util.module_from_spec(spec)
        sys.modules['xyn_ux_pkg.plugin']=cls.p
        spec.loader.exec_module(cls.p)
    def test_success_has_human_credits_not_protocol_dump(self):
        p=self.p
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {'LOCALAPPDATA':tmp}):
            response=p._execute('Compare two survey designs',platform='local',runner_factory=lambda:MockReviewer([review_output]))
            self.assertIn('Fuyuka',response)
            # The real bridge adds Reika after Rinne (D-5 provisional checker).
            self.assertIn('Reika',response)
            self.assertIn('lolos',response)
            self.assertNotIn('XYN_STATUS',response)
            self.assertNotIn('EVIDENCE_ID',response)
            self.assertNotIn('DIRECT_PROFILE',response)
            self.assertEqual(len(list((pathlib.Path(tmp)/'XynPersonaRuns').glob('xyn-*.json'))),1)
    def test_substantive_qa_reject_has_human_block_and_saved_evidence(self):
        p=self.p
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {'LOCALAPPDATA':tmp}):
            response=p._execute('Compare two survey designs',platform='local',runner_factory=lambda:MockReviewer(['VERDICT: FAIL\nFalse confidence.']))
            self.assertIn('Kotoha',response)
            self.assertIn('tahan',response)
            self.assertNotIn('PARTIAL_NOT_VERIFIED',response)
            self.assertNotIn('NOT_TESTED',response)
            self.assertEqual(len(list((pathlib.Path(tmp)/'XynPersonaRuns').glob('xyn-*.json'))),1)
    def test_status_persona_not_false_unverified_claim(self):
        p=self.p
        with patch.object(p,'_authorized',return_value=True):
            response=p.command('status')
        self.assertIn('Gua siap',response)
        self.assertNotIn('still require live proof',response)

if __name__=='__main__':unittest.main()


