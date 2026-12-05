"""Regression: XYN installer excludes main Hermes controller profile by design.

Real expert profiles use -p <profile>, but controller uses owner-owned Hermes main
SOUL. No tests here call external Hermes or connect to credentials.
"""
import importlib.util
import json
import pathlib
import subprocess
import unittest
from unittest.mock import patch

from tests.hermes_support import review_output
ROOT=pathlib.Path(__file__).resolve().parents[2]
PATH=ROOT/'integrations'/'hermes'/'plugin'/'xyn-orchestrator'/'xyn_bridge.py'
spec=importlib.util.spec_from_file_location('xyn_controller_contract',PATH)
bridge=importlib.util.module_from_spec(spec)
spec.loader.exec_module(bridge)

class ControllerLaunchContract(unittest.TestCase):
    def test_registered_persona_contexts_fit_the_configured_limit(self):
        registry=json.loads((ROOT/'personas'/'registry.json').read_text('utf8'))
        runner=bridge.HermesRunner(exe='C:/Hermes/hermes.exe')
        for persona in registry:
            with self.subTest(persona=persona['id']):
                context,_=runner._competency_context(persona['id'],'default',None)
                self.assertLessEqual(len(context),bridge.MAX_COMPETENCY)
        for persona_id,phase in (('XYN-01','reconciliation'),('XYN-13','review')):
            with self.subTest(persona=persona_id,phase=phase):
                context,_=runner._competency_context(persona_id,phase,None)
                self.assertLessEqual(len(context),bridge.MAX_COMPETENCY)

    def test_controller_argv_matches_successful_v02_runtime_without_profile(self):
        with patch.object(bridge.subprocess,'run',return_value=subprocess.CompletedProcess([],0,'{}','')) as mocked:
            runner=bridge.HermesRunner(exe='C:/Hermes/hermes.exe')
            result=runner.run(bridge.routing_prompt('Compare two surveys'))
        args=mocked.call_args.args[0]
        self.assertEqual(args,['C:/Hermes/hermes.exe','chat','--cli','-Q','-t','search','--query-file','-'])
        self.assertEqual(result['mode'],'CONTROLLER_ONESHOT')
        self.assertEqual(result['profile'],'owner-main-controller')
        self.assertIn('Ritsuka Xyn',mocked.call_args.kwargs['input'])
        self.assertIn('Quinella',mocked.call_args.kwargs['input'])
        self.assertNotIn('dedicated 01_xyn_ritsuka-orchestrator profile',mocked.call_args.kwargs['input'])
    def test_specialist_and_reviewers_continue_using_real_profiles(self):
        for name in ('03_xyn_fuyuka-researcher','13_xyn_rinne-tester','14_xyn_reika-auditor'):
            with self.subTest(profile=name),patch.object(bridge.subprocess,'run',return_value=subprocess.CompletedProcess([],0,'OK','')) as mocked:
                runner=bridge.HermesRunner(exe='C:/Hermes/hermes.exe')
                result=runner.run('Read only task',name)
            self.assertEqual(mocked.call_args.args[0][:6],['C:/Hermes/hermes.exe','-p',name,'chat','--cli','-Q'])
            self.assertEqual(result['mode'],'DIRECT_PROFILE')
    def test_preexisting_xyn_profiles_are_not_required_for_controller(self):
        self.assertNotIn(bridge.CONTROLLER,bridge.ROSTER)
        with patch.object(bridge.subprocess,'run',return_value=subprocess.CompletedProcess([],0,'{}','')) as mocked:
            bridge.HermesRunner(exe='hermes.exe').run('route')
        self.assertNotIn('-p',mocked.call_args.args[0])
    def test_nonzero_exit_is_sanitized_not_raw_stderr(self):
        leak='Bearer secret-very-private-token'
        with patch.object(bridge.subprocess,'run',return_value=subprocess.CompletedProcess([],1,'',leak)):
            with self.assertRaises(bridge.BridgeError) as err:
                bridge.HermesRunner(exe='hermes.exe').run('route')
        self.assertIn('PROCESS_EXIT',str(err.exception))
        self.assertNotIn(leak,str(err.exception))
    def test_missing_profile_disclosed_as_category_not_raw_detail(self):
        with patch.object(bridge.subprocess,'run',return_value=subprocess.CompletedProcess([],1,'','Error: profile not found at C:/Secret/path')):
            with self.assertRaises(bridge.BridgeError) as err:
                bridge.HermesRunner(exe='hermes.exe').run('read only','03_xyn_fuyuka-researcher')
        self.assertIn('PROFILE_MISSING',str(err.exception))
        self.assertNotIn('C:/Secret',str(err.exception))
    def test_readonly_default_controller_context_in_all_messages(self):
        obj={'profile':'03_xyn_fuyuka-researcher','role':'lead','objective':'Compare','output':'True conditional reasoning',
             'qa_profile':'13_xyn_rinne-tester','qa_verdict':'PASS','qa_detail':'VERDICT: PASS\nCorrect'}
        self.assertIn('Ritsuka Xyn',bridge.routing_prompt('Survey'))
        self.assertIn('Ritsuka Xyn',bridge.routing_format_repair_prompt('Survey','junk'))
        self.assertIn('Ritsuka Xyn',bridge.synthesis_prompt('Survey',[obj]))

if __name__=='__main__':unittest.main()

class EndToEndMockCLITests(unittest.TestCase):
    def test_full_readonly_bridge_from_default_controller_to_qa_to_synthesis(self):
        """Mock process simulates real missing-controller-profile, refuses wrong argv."""
        seen=[]
        def fake_hermes(argv, **kwargs):
            seen.append(argv)
            # XYN v2 doesn't install 01_xyn_ritsuka-orchestrator: reproduces failed v0.3.3 argv.
            if argv[:3] == ['C:/Hermes/hermes.exe','-p','01_xyn_ritsuka-orchestrator']:
                return subprocess.CompletedProcess(argv,1,'','Unknown profile 01_xyn_ritsuka-orchestrator')
            prompt=kwargs['input']
            if 'machine-parsed routing' in prompt:
                return subprocess.CompletedProcess(argv,0,'{"kind":"specialist","specialists":[{"profile":"03_xyn_fuyuka-researcher","objective":"Survey sampling analysis"}],"parallel":false}','')
            if argv[1:3]==['-p','03_xyn_fuyuka-researcher']:
                return subprocess.CompletedProcess(argv,0,'With comparable designs, the larger sample has lower sampling error, not automatically lower selection bias.','')
            if 'ARTIFACT EVIDENCE ID: ' in prompt and argv[1]=='-p':
                return subprocess.CompletedProcess(argv,0,review_output(prompt),'')
            if argv[1:3]==['-p','14_xyn_reika-auditor']:
                return subprocess.CompletedProcess(argv,0,review_output(prompt),'')
            if 'EXECUTION TRACE:' in prompt and argv[1]=='chat':
                return subprocess.CompletedProcess(argv,0,'Dalam analisis konseptual, survei B lebih presisi secara sampling bila metodenya sebanding; bukan otomatis lebih tepercaya.','')
            return subprocess.CompletedProcess(argv,1,'','Unexpected invocation')
        with patch.object(bridge.subprocess,'run',side_effect=fake_hermes):
            trace=bridge.run_bridge(bridge.HermesRunner(exe='C:/Hermes/hermes.exe'), 'Bandingkan dua survei hipotetis')
        self.assertEqual(trace['state'],'COMPLETED',trace)
        self.assertEqual(trace['mode'],'DIRECT_PROFILE')
        self.assertEqual(trace['verification']['qa_accepted'],1)
        self.assertEqual(trace['specialists'][0]['qa_profile'],'xyn-14-aud')
        self.assertEqual([r['qa_profile'] for r in trace['specialists'][0]['qa_reviews']],
                         ['xyn-09-ai','xyn-13-test','xyn-14-aud'])
        self.assertEqual(trace['specialists'][0]['qa_verdict'],'PASS')
        self.assertEqual(len(seen),6)
        self.assertEqual(seen[0][:6],['C:/Hermes/hermes.exe','chat','--cli','-Q','-t','search'])
        self.assertEqual(seen[1][1:3],['-p','03_xyn_fuyuka-researcher'])
        self.assertEqual(seen[2][1:3],['-p','09_xyn_kotoha-ai'])
        self.assertEqual(seen[3][1:3],['-p','13_xyn_rinne-tester'])
        self.assertEqual(seen[4][1:3],['-p','14_xyn_reika-auditor'])
        self.assertEqual(seen[5][:6],['C:/Hermes/hermes.exe','chat','--cli','-Q','-t','search'])

    def test_package_install_contract_has_034_exact_tag(self):
        deploy=(ROOT/'integrations'/'hermes'/'legacy'/'Deploy-XYN-Gateway.ps1').read_text('utf8')
        audit=(ROOT/'integrations'/'hermes'/'legacy'/'Audit-XYN-Gateway.ps1').read_text('utf8')
        yaml=(ROOT/'integrations'/'hermes'/'plugin'/'xyn-orchestrator'/'plugin.yaml').read_text('utf8')
        self.assertIn('0\\.3(?:\\.0|\\.1|\\.2|\\.3|\\.4)?',deploy)
        self.assertIn('0\\.3\\.4',audit)
        self.assertIn('version: 0.3.4',yaml)


