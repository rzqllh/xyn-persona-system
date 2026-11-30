"""Offline gateway plugin contracts. No Hermes runtime/network/credentials used."""
import importlib.util
import json
import os
import pathlib
import tempfile
import types
import unittest
from unittest.mock import patch

from tests.hermes_support import review_output

ROOT = pathlib.Path(__file__).resolve().parents[2]
PKG = ROOT / 'integrations' / 'hermes' / 'plugin' / 'xyn-orchestrator'
# Emulate the plugin namespaced import used by Hermes.
import sys
package = types.ModuleType('xyn_testpkg')
package.__path__ = [str(PKG)]
sys.modules['xyn_testpkg'] = package
spec = importlib.util.spec_from_file_location('xyn_testpkg.gateway', PKG / '__init__.py')
p = importlib.util.module_from_spec(spec)
sys.modules['xyn_testpkg.gateway'] = p
spec.loader.exec_module(p)


class Source:
    def __init__(self, user_id, chat_type='private'):
        self.user_id, self.chat_type = user_id, chat_type


class FakeContext:
    def __init__(self):
        self.commands = []
        self.tools = []
    def register_command(self, *args, **kwargs):
        self.commands.append((args, kwargs))
    def register_tool(self, *args, **kwargs):
        self.tools.append((args, kwargs))


class FakeRunner:
    def run(self, prompt, profile=None):
        if profile is not None and 'ARTIFACT EVIDENCE ID: ' in prompt:
            return {'text':review_output(prompt), 'seconds':0.01}
        if profile is None and 'machine-parsed routing' in prompt:
            return {'text':'{"kind":"specialist","specialists":[{"profile":"03_xyn_fuyuka-researcher","objective":"Assess methodology"}],"parallel":false}', 'seconds':0.01}
        if profile is None:
            return {'text':'Fuyuka analyzed', 'seconds':0.01}
        return {'text':'Sample size alone cannot establish survey validity.', 'seconds':0.01}


class PluginTests(unittest.TestCase):
    def test_register_public_extensions(self):
        c = FakeContext()
        p.register(c)
        self.assertEqual(c.commands[0][0][0], 'xyn')
        self.assertEqual(c.tools[0][1]['name'], 'xyn_delegate')
        self.assertEqual(c.tools[0][1]['toolset'], 'xyn')

    def test_denies_unauthorized_and_group_without_inference(self):
        with patch.object(p, '_policy', return_value={'telegram_user_ids':['123456789']}):
            for platform, source in [('telegram', Source(999999999)), ('telegram', Source(123456789, 'group')),
                                     ('telegram', None), ('discord', Source(123456789)), ('', None)]:
                with self.subTest(platform=platform, source=source):
                    with patch.object(p, 'run_bridge', side_effect=AssertionError('Should not run')):
                        response = p._execute('Research', platform=platform, source=source)
                        self.assertIn('Akses', response)

    def test_legacy_hermes_0222_scoped_context_support(self):
        # Old 0.22.2 only invokes handler(raw_args); it binds ContextVars
        # around that invocation instead of forwarding platform/source kwargs.
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {'LOCALAPPDATA':d}):
            with patch.object(p, '_policy', return_value={'telegram_user_ids':['123456789']}):
                with patch.object(p, '_legacy_session_context', return_value=('telegram', '123456789', 'dm')):
                    result = p._execute('Compare surveys', platform='', source=None, runner_factory=FakeRunner)
                    self.assertIn('Fuyuka', result)
                with patch.object(p, '_legacy_session_context', return_value=('telegram', '123456789', 'group')):
                    result = p._execute('Compare surveys', platform='', source=None, runner_factory=FakeRunner)
                    self.assertIn('Akses', result)
                with patch.object(p, '_legacy_session_context', return_value=('telegram', '123456789', 'dm')):
                    result = p._execute('Compare surveys', platform='discord', source=None, runner_factory=FakeRunner)
                    self.assertIn('Akses', result)
                with patch.object(p, '_legacy_session_context', return_value=('telegram', '', 'dm')):
                    result = p._execute('Compare surveys', platform='', source=None, runner_factory=FakeRunner)
                    self.assertIn('Akses', result)

    def test_status_and_help_require_owner(self):
        with patch.object(p, '_policy', return_value={'telegram_user_ids':['123456789']}):
            with patch.object(p, '_legacy_session_context', return_value=('telegram','999999999','dm')):
                self.assertIn('Akses', p.command('status'))
                self.assertIn('Akses', p.command('help'))
            with patch.object(p, '_legacy_session_context', return_value=('telegram','123456789','dm')):
                self.assertIn('Gua siap', p.command('status'))
                self.assertIn('Tulis /xyn', p.command('help'))

    def test_rejects_explicit_source_conflicting_with_scoped_user(self):
        with patch.object(p, '_policy', return_value={'telegram_user_ids':['123456789']}):
            with patch.object(p, '_legacy_session_context', return_value=('telegram','999999999','dm')):
                self.assertFalse(p._authorized('telegram', Source(123456789)))

    def test_report_saved_on_invalid_qa_provenance(self):
        class CorruptTrace(FakeRunner):
            pass
        trace = {'run_id':'0123456789abcdef','state':'COMPLETED','mode':'DIRECT_PROFILE',
                 'specialists':[{'profile':'03_xyn_fuyuka-researcher','status':'COMPLETED','mode':'DIRECT_PROFILE',
                                  'qa_profile':'wrong-reviewer','qa_verdict':'PASS','qa_detail':'no'}],
                 'verification':{'qa_accepted':1,'qa_total':1,'specialists_total':1,'specialists_completed':1},
                 'controller':{'final':'Domain answer'}}
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {'LOCALAPPDATA':d}):
            with patch.object(p, 'run_bridge', return_value=trace):
                result = p._execute('Analyze surveys', platform='local', runner_factory=CorruptTrace)
                self.assertIn('Gua', result)
                self.assertEqual(len(list((pathlib.Path(d)/'XynPersonaRuns').glob('*.json'))), 1)

    def test_owner_telegram_dm_goes_through_actual_bridge(self):
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {'LOCALAPPDATA':d}):
            with patch.object(p, '_policy', return_value={'telegram_user_ids':['123456789']}):
                response = p._execute('Compare surveys', platform='telegram', source=Source(123456789), runner_factory=FakeRunner)
            self.assertIn('Reika', response)
            self.assertIn('lolos', response)
            self.assertNotIn('QA=1/1', response)
            paths = list((pathlib.Path(d) / 'XynPersonaRuns').glob('*.json'))
            self.assertEqual(len(paths), 1)
            self.assertEqual(json.loads(paths[0].read_text('utf-8'))['specialists'][0]['qa_verdict'], 'PASS')

    def test_provenance_comes_from_actual_qa_trace_not_synthesis_claim(self):
        from xyn_testpkg.gateway import _verified_provenance
        from xyn_testpkg.gateway import xyn_bridge as bridge
        class MisattributingRunner(FakeRunner):
            def run(self, prompt, profile=None):
                res = super().run(prompt, profile)
                if profile is None and "EXECUTION TRACE:" in prompt:
                    res["text"] = "Trace tidak mencantumkan Rinne atau Reika."
                return res
        trace = bridge.run_bridge(MisattributingRunner(), "Compare hypothetical survey designs")
        self.assertEqual(trace["state"], "COMPLETED")
        self.assertIn("03_xyn_fuyuka-researcher -> 14_xyn_reika-auditor (Reika): PASS", _verified_provenance(trace))
        reviewed = trace["specialists"][0]["output"]
        trace["specialists"][0]["output"] = "Unreviewed revision"
        with self.assertRaises(p.BridgeError):
            _verified_provenance(trace)
        trace["specialists"][0]["output"] = reviewed
        trace["verification"]["qa_accepted"] = 0
        with self.assertRaises(p.BridgeError):
            _verified_provenance(trace)

    def test_provenance_reika_independent_qa_when_rinne_is_author(self):
        from xyn_testpkg.gateway import _verified_provenance
        from xyn_testpkg.gateway import xyn_bridge as bridge
        trace = bridge.run_bridge(FakeRunner(), "Draft test plan", manual_lead=bridge.QA)
        # Owner decision D-5 still marks Reika's checker mapping PROVISIONAL.
        self.assertEqual(trace["state"], "PARTIAL_NOT_VERIFIED")
        item = trace["specialists"][0]
        self.assertTrue(item["qa_reviews"][-1].get("qa_accepted"))
        self.assertFalse(p.has_accepted_review(item))
        self.assertEqual(item["qa_profile"], bridge.AUDITOR)
        self.assertEqual(item["qa_reviews"][0]["qa_profile"], bridge.AUDITOR)
        self.assertFalse(p.has_accepted_review(item))

    def test_ordinary_chat_remains_direct(self):
        class Direct(FakeRunner):
            def run(self, prompt, profile=None):
                if profile is None and 'machine-parsed routing' in prompt:
                    return {'text':'{"kind":"direct","specialists":[],"parallel":false}', 'seconds':0}
                return super().run(prompt, profile)
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {'LOCALAPPDATA':d}):
            text = p._execute('Hi', platform='local', runner_factory=Direct)
            self.assertNotIn('EXECUTION=', text)
            self.assertNotIn('QA=', text)

    def test_fail_closed_and_safe_error(self):
        class BadRunner(FakeRunner):
            def run(self, prompt, profile=None):
                if profile == '03_xyn_fuyuka-researcher':
                    raise p.BridgeError('secret C:\\private-path')
                return super().run(prompt, profile)
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {'LOCALAPPDATA':d}):
            result = p._execute('Research', platform='local', runner_factory=BadRunner)
            self.assertIn('belum berhasil', result)
            self.assertNotIn('private-path', result)

    def test_invalid_task_and_busy(self):
        self.assertIn('Tugasnya', p._execute('  ', platform='local'))
        self.assertTrue(p._LOCK.acquire(blocking=False))
        try:
            self.assertIn('masih mengoordinasikan', p._execute('Research', platform='local'))
        finally:
            p._LOCK.release()

    def test_allowlist_raises_if_missing_or_invalid(self):
        with patch.object(p, '_ROOT', pathlib.Path('/missing/xyn-plugin')):
            with self.assertRaises(p.BridgeError):
                p._policy()

    def test_tool_denies_without_gateway_platform(self):
        data = json.loads(p.tool_handler({'task':'Analyze surveys'}))
        self.assertIn('Akses', data['result'])
        self.assertEqual(data['mode'], 'UNAVAILABLE')


if __name__ == '__main__':
    unittest.main()

