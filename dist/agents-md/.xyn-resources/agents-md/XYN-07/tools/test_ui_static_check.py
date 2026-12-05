"""Regression tests for ui_static_check. Stdlib only: py -3.10 -m unittest discover -s <this dir>."""
from __future__ import annotations

import contextlib
import io
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import ui_static_check as check

HERE = pathlib.Path(__file__).resolve().parent
FIXTURES = HERE.parent / "fixtures"
PASS = FIXTURES / "pass"
DEFECTS = FIXTURES / "defects"


def rules(folder: pathlib.Path) -> list[str]:
    found: list[str] = []
    for path in sorted(folder.glob("*.html")):
        found.extend(item["rule"] for item in check.check_file(path))
    return found


class FixtureTests(unittest.TestCase):
    def test_pass_fixtures_are_clean(self):
        self.assertEqual(rules(PASS), [])

    def test_defect_fixture_triggers_each_expected_rule(self):
        expected = {
            "landmark-main",
            "heading-h1-multiple",
            "heading-first-not-h1",
            "heading-skip",
            "heading-empty",
            "img-alt-missing",
            "img-alt-filename",
            "label-missing",
            "label-for-target",
            "click-non-interactive",
            "tab-selected-missing",
            "tabpanel-label-missing",
            "aria-ref-missing",
            "tabindex-positive",
            "dialog-modal-hint-missing",
            "dialog-before-opener",
            "skip-link-target",
            "tap-target-small",
        }
        self.assertLessEqual(expected, set(rules(DEFECTS)))


class UnitTests(unittest.TestCase):
    def test_label_and_aria_name_are_accepted(self):
        html = '<main><h1>t</h1><form><label for="a">A</label><input id="a" autocomplete="off"><input aria-label="B" type="search" autocomplete="off"></form></main>'
        self.assertEqual(check.check_html(html), [])

    def test_heading_skip_and_recovery(self):
        html = '<main><h1>t</h1><h3>a</h3><h2>b</h2></main>'
        self.assertEqual([f["rule"] for f in check.check_html(html)], ["heading-skip"])

    def test_hidden_dialog_is_not_reported_for_order(self):
        html = '<main><h1>t</h1><button aria-haspopup="dialog" onclick="x">o</button><div role="dialog" aria-label="d" hidden></div></main>'
        self.assertEqual(check.check_html(html), [])

    def test_css_touch_tap_target(self):
        css = "@media (pointer: coarse) { .btn { width: 20px; padding: 0; } }"
        self.assertIn("touch-padding-missing", [f["rule"] for f in check.check_css(css)])

    def test_visually_hidden_clip_is_ignored(self):
        css = ".sr-only { width: 1px; height: 1px; clip: rect(0 0 0 0); }"
        self.assertEqual(check.check_css(css), [])

    def test_exit_codes(self):
        sink = io.StringIO()
        with contextlib.redirect_stdout(sink):
            self.assertEqual(check.main([str(DEFECTS), "--json"]), 1)
            self.assertEqual(check.main([str(PASS), "--strict", "--json"]), 0)
        self.assertEqual(sink.getvalue().count("[]"), 1)


if __name__ == "__main__":
    unittest.main()