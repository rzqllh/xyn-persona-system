"""Regression tests for webhook_receiver_harness.

Stdlib only. Run from this directory:

    py -3.13 -m unittest discover -s tools -v

Each scenario is also asserted individually so a failure names the broken
property, and the CLI entrypoint is exercised to guard the PASS/FAIL table
and the exit codes a CI or QA run depends on.
"""

from __future__ import annotations

import contextlib
import io
import pathlib
import sys
import unittest

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

import webhook_receiver_harness as harness


def run_main() -> tuple[int, str]:
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        code = harness.main([])
    return code, buffer.getvalue()


class ScenarioTests(unittest.TestCase):
    def assert_scenario(self, fn) -> harness.Outcome:
        outcome = fn()
        self.assertTrue(outcome.passed, f"{outcome.name}: {outcome.detail}")
        return outcome

    def test_valid_signature_accepted(self):
        self.assert_scenario(harness.scenario_valid_signature_accepted)

    def test_bad_signature_rejected(self):
        self.assert_scenario(harness.scenario_bad_signature_rejected)

    def test_stale_timestamp_rejected(self):
        self.assert_scenario(harness.scenario_stale_timestamp_rejected)

    def test_future_timestamp_rejected(self):
        self.assert_scenario(harness.scenario_future_timestamp_rejected)

    def test_timestamp_boundary_accepted(self):
        self.assert_scenario(harness.scenario_timestamp_boundary_accepted)

    def test_tampered_body_rejected(self):
        self.assert_scenario(harness.scenario_tampered_body_rejected)

    def test_duplicate_delivery_one_effect(self):
        self.assert_scenario(harness.scenario_duplicate_delivery_one_effect)

    def test_contradictory_redelivery_surfaced(self):
        self.assert_scenario(harness.scenario_contradictory_redelivery_surfaced)

    def test_out_of_order_older_ignored(self):
        self.assert_scenario(harness.scenario_out_of_order_older_ignored)

    def test_out_of_order_gap_held(self):
        self.assert_scenario(harness.scenario_out_of_order_gap_held)

    def test_timeout_then_retry_one_side_effect(self):
        self.assert_scenario(harness.scenario_timeout_then_retry_one_side_effect)

    def test_unsupported_version_rejected(self):
        self.assert_scenario(harness.scenario_unsupported_version_rejected)

    def test_malformed_body_rejected(self):
        self.assert_scenario(harness.scenario_malformed_body_rejected)


class SignatureTests(unittest.TestCase):
    def test_signature_is_deterministic(self):
        body = harness.serialize(harness.make_event("e1", "inv-1"))
        self.assertEqual(harness.sign(harness.SECRET, 1000, body),
                         harness.sign(harness.SECRET, 1000, body))

    def test_timestamp_is_inside_signed_message(self):
        body = harness.serialize(harness.make_event("e1", "inv-1"))
        self.assertNotEqual(harness.sign(harness.SECRET, 1000, body),
                            harness.sign(harness.SECRET, 1001, body))

    def test_signature_format(self):
        sig = harness.sign(harness.SECRET, 1000, b"x")
        self.assertTrue(sig.startswith("sha256="))
        self.assertEqual(len(sig), len("sha256=") + 64)
        self.assertEqual(sig, sig.lower())


class IdempotencyTests(unittest.TestCase):
    def test_three_duplicate_deliveries_one_effect(self):
        store = harness.Store()
        recv = harness.Receiver(store)
        body = harness.make_event("e1", "inv-1")
        for offset in range(3):
            response = harness.deliver(recv, body, now=1000 + offset)
            self.assertEqual(response.status, 200)
        self.assertEqual(store.invoice("inv-1").effects, 1)

    def test_same_event_id_different_payload_is_rejected(self):
        store = harness.Store()
        recv = harness.Receiver(store)
        harness.deliver(recv, harness.make_event("e1", "inv-1"), now=1000)
        altered = harness.make_event("e1", "inv-1", amount_minor=99)
        response = harness.deliver(recv, altered, now=1001)
        self.assertEqual(response.status, 409)
        self.assertEqual(response.body.get("error"), "event_id_reused")
        self.assertEqual(store.invoice("inv-1").effects, 1)

    def test_gap_redelivery_after_predecessor_applies(self):
        store = harness.Store()
        recv = harness.Receiver(store)
        gap = harness.deliver(recv, harness.make_event("e2", "inv-1", seq=2), now=1000)
        self.assertEqual(gap.status, 409)
        self.assertNotIn("e2", store.seen_events)
        first = harness.deliver(recv, harness.make_event("e1", "inv-1", seq=1), now=1001)
        self.assertEqual(first.body.get("outcome"), "ok")
        redo = harness.deliver(recv, harness.make_event("e2", "inv-1", seq=2), now=1002)
        self.assertEqual(redo.body.get("outcome"), "already_paid")
        self.assertEqual(store.invoice("inv-1").effects, 1)

    def test_same_seq_distinct_event_is_a_conflict(self):
        store = harness.Store()
        recv = harness.Receiver(store)
        harness.deliver(recv, harness.make_event("e1", "inv-1", seq=1), now=1000)
        store.applied_seq["inv-1"] = 0  # bookkeeping lag after a crash
        response = harness.deliver(recv, harness.make_event("e2", "inv-1", seq=1), now=1001)
        self.assertEqual(response.body.get("outcome"), "conflict")
        self.assertEqual(len(store.conflicts), 1)
        self.assertEqual(store.invoice("inv-1").effects, 1)

    def test_invalid_signature_records_nothing(self):
        store = harness.Store()
        recv = harness.Receiver(store)
        response = harness.deliver(recv, harness.make_event("e1", "inv-1"),
                                   now=1000, secret=b"wrong")
        self.assertEqual(response.status, 401)
        self.assertEqual(store.seen_events, {})
        self.assertEqual(store.applied_seq, {})


class CliTests(unittest.TestCase):
    def test_main_reports_all_pass_and_exit_zero(self):
        code, output = run_main()
        self.assertEqual(code, 0, output)
        self.assertIn("SUMMARY: 13/13 PASS", output)
        self.assertNotIn("FAIL", output)

    def test_every_scenario_reports_pass(self):
        outcomes = harness.run_all()
        self.assertEqual(len(outcomes), 13)
        self.assertEqual([o.name for o in outcomes if not o.passed], [])

    def test_table_has_header_and_separator(self):
        _, output = run_main()
        lines = output.splitlines()
        self.assertTrue(lines[0].startswith("RESULT"))
        self.assertTrue(set(lines[1]) <= {"-", " "})


if __name__ == "__main__":
    unittest.main()