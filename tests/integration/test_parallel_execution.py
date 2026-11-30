"""v0.2 boundary: concurrency of authors, serialization of one reviewer, no data leaked."""
from __future__ import annotations
import importlib.util
import json
import pathlib
import tempfile
import threading
import time
import unittest

from tests.hermes_support import review_output

FILE = pathlib.Path(__file__).resolve().parents[2] / "integrations" / "hermes" / "plugin" / "xyn-orchestrator" / "xyn_bridge.py"
spec = importlib.util.spec_from_file_location("xyn_bridge_v02", FILE)
b = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(b)


AUTHOR_SLUGS = ("04_xyn_miori-designer", "07_xyn_hibiki-frontend", "21_xyn_suzune-performance")

class SerialReviewer:
    def __init__(self):
        self.authors_started = threading.Barrier(3, timeout=10)
        self.review_lock = threading.Lock()
        self.qa_parallel_violation = False
        self.authors = []
        self.reviewed = []

    def run(self, prompt, profile=None):
        if "ARTIFACT EVIDENCE ID: " not in prompt and any(profile in (slug, stable) for slug in AUTHOR_SLUGS for stable in (slug, b.SLUG_TO_ID.get(slug))):
            self.authors_started.wait()
            self.authors.append(profile)
            return {"text": f"Result from {profile}", "seconds": 0.01}
        if "ARTIFACT EVIDENCE ID: " in prompt:
            if not self.review_lock.acquire(blocking=False):
                self.qa_parallel_violation = True
                raise b.BridgeError("concurrent reviewer")
            try:
                time.sleep(0.01)
                self.reviewed.append(prompt)
            finally:
                self.review_lock.release()
            return {"text": review_output(prompt), "seconds": 0.01}
        assert profile is None, profile
        return {"text": "Ritsuka final synthesis", "seconds": 0.01}


class TestV02(unittest.TestCase):
    def test_three_authors_parallel_but_reviewers_are_serial(self):
        r = SerialReviewer()
        trace = b.run_bridge(r, "Hypothetical onboarding", manual_lead="04_xyn_miori-designer",
                             manual_support=["07_xyn_hibiki-frontend", "21_xyn_suzune-performance"])
        self.assertEqual(trace["state"], "COMPLETED")
        self.assertEqual(len(r.authors), 3)
        self.assertEqual(len(r.reviewed), sum(len([p for p in item["qa_reviews"]]) for item in trace["specialists"]))
        self.assertFalse(r.qa_parallel_violation)
        self.assertEqual(trace["verification"], {"specialists_completed": 3, "specialists_total": 3,
                                                  "qa_accepted": 3, "qa_total": 3})
        for item in trace["specialists"]:
            receipts = [r["qa_profile"] for r in item["qa_reviews"]]
            self.assertEqual(receipts[:len(b._reviewers_for(item["profile"]))], list(b._reviewers_for(item["profile"])))
            self.assertTrue(all(r["qa_accepted"] for r in item["qa_reviews"]))

    def test_diagnose_only_status_no_owner_content(self):
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(d) / "report.json"
            path.write_text(json.dumps({
                "run_id": "abcd", "state": "PARTIAL_NOT_VERIFIED", "mode": "DIRECT_PROFILE",
                "native_delegation": False, "owner_task": "private-task",
                "specialists": [
                    {"profile": "04_xyn_miori-designer", "status": "COMPLETED", "mode": "DIRECT_PROFILE",
                     "output": "SENSITIVE_SECRET", "qa_verdict": "PASS"},
                    {"profile": "07_xyn_hibiki-frontend", "status": "COMPLETED", "mode": "DIRECT_PROFILE",
                     "qa_profile": "13_xyn_rinne-tester", "qa_verdict": "NOT_TESTED",
                     "qa_error": "Hermes 13_xyn_rinne-tester returned exit 9; private details"},
                    {"profile": "21_xyn_suzune-performance", "status": "COMPLETED", "mode": "DIRECT_PROFILE",
                     "qa_profile": "13_xyn_rinne-tester", "qa_verdict": "FAIL",
                     "qa_detail": "VERDICT: FAIL\nSENSITIVE_REASON"}
                ]}), encoding="utf-8")
            out = b.report_diagnosis(path)
            self.assertEqual(len(out["contributors"]), 3)
            self.assertEqual(out["contributors"][1]["error_type"], "NONZERO_EXIT")
            self.assertEqual(out["contributors"][2]["error_type"], "QA_REJECTED")
            self.assertNotIn("SENSITIVE", json.dumps(out))
            self.assertNotIn("private-task", json.dumps(out))
            self.assertNotIn("private details", json.dumps(out))

    def test_report_failure_says_which_profile_no_claim_of_pass(self):
        class FailsOne:
            def run(self, prompt, profile=None):
                if profile == "07_xyn_hibiki-frontend":
                    raise b.BridgeError("subprocess returned exit 1")
                if "ARTIFACT EVIDENCE ID: " in prompt:
                    return {"text":review_output(prompt), "seconds":0}
                return {"text":"Some response", "seconds":0}
        trace = b.run_bridge(FailsOne(), "Scenario", manual_lead="04_xyn_miori-designer", manual_support=["07_xyn_hibiki-frontend"])
        self.assertEqual(trace["state"], "PARTIAL_NOT_VERIFIED")
        self.assertIn("07_xyn_hibiki-frontend", trace["controller"]["final"])
        self.assertNotIn("PASS", trace["controller"]["final"])


if __name__ == '__main__':
    unittest.main()

