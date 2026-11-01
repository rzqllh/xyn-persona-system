import importlib.util
import pathlib
import unittest
root = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('xyn_evidence_audit', root / 'integrations' / 'hermes' / 'installers' / 'Audit-XYN-Evidence.py')
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class EvidenceTests(unittest.TestCase):
    def make(self):
        return {'run_id':'1234567890123456','state':'COMPLETED','mode':'DIRECT_PROFILE',
                'verification':{'qa_accepted':1,'qa_total':1,'specialists_completed':1,'specialists_total':1},
                'controller':{'final':'This is domain analysis.'},
                'specialists':[{'profile':'xyn-03-res','status':'COMPLETED','mode':'DIRECT_PROFILE','output':'evidence',
                                'qa_profile':'xyn-13-test','qa_mode':'DIRECT_PROFILE','qa_verdict':'PASS',
                                'qa_detail':'VERDICT: PASS\nEvidence supported.'}]}
    def test_consistent(self):
        data=self.make()
        self.assertEqual(mod.summarize(data)['status'],'EVIDENCE_CONSISTENT')
    def test_wrong_reviewer(self):
        data=self.make();data['specialists'][0]['qa_profile']='xyn-14-aud'
        self.assertEqual(mod.summarize(data)['status'],'NOT_VERIFIED')
    def test_wrong_count(self):
        data=self.make();data['verification']['qa_accepted']=0
        self.assertEqual(mod.summarize(data)['status'],'NOT_VERIFIED')
    def test_bad_review_text(self):
        data=self.make();data['specialists'][0]['qa_detail']='VERDICT: FAIL\nNo'
        self.assertEqual(mod.summarize(data)['status'],'NOT_VERIFIED')
    def test_rinne_reika(self):
        data=self.make();data['specialists'][0]['profile']='xyn-13-test';data['specialists'][0]['qa_profile']='xyn-14-aud'
        self.assertEqual(mod.summarize(data)['status'],'EVIDENCE_CONSISTENT')
    def test_partial(self):
        data=self.make();data['state']='PARTIAL_NOT_VERIFIED'
        self.assertEqual(mod.summarize(data)['status'],'NOT_VERIFIED')

