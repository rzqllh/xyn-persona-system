from __future__ import annotations

import csv
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

COMPETENCY = pathlib.Path(__file__).resolve().parents[2] / "personas" / "04_xyn_miori-designer" / "competencies"


class LocalDesignLibraryTests(unittest.TestCase):
    def invoke(self, competency: pathlib.Path, *arguments: str, cwd: pathlib.Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", str(competency / "design-library" / "design_library.py"), *arguments],
            cwd=cwd,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
            capture_output=True,
            text=True,
            check=False,
        )

    def test_standalone_copy_drafts_distinct_designs_without_upstream(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary)
            copy = root / "competencies"
            shutil.copytree(COMPETENCY, copy)
            other_working_directory = root / "elsewhere"
            other_working_directory.mkdir()
            self.assertFalse((root / "upstream").exists())

            saas = self.invoke(
                copy, "draft", "SaaS (General)", "--context", "ux-focused",
                cwd=other_working_directory,
            )
            academic = self.invoke(
                copy, "draft", "academic journal scholarly publishing",
                cwd=other_working_directory,
            )

            self.assertEqual(saas.returncode, 0, saas.stderr)
            self.assertEqual(academic.returncode, 0, academic.stderr)
            saas_result = json.loads(saas.stdout)
            academic_result = json.loads(academic.stdout)
            self.assertEqual(saas_result["product"], "SaaS (General)")
            self.assertEqual(academic_result["product"], "Academic Journal / Scholarly Publishing")
            self.assertNotEqual(saas_result["layout_candidate"], academic_result["layout_candidate"])
            self.assertNotEqual(
                saas_result["typography_candidates"][0]["name"],
                academic_result["typography_candidates"][0]["name"],
            )
            self.assertTrue(all(item["normal_text_aa"] == "pass" for item in saas_result["color_seed"]))
            self.assertTrue(all(item["contrast"] < 4.5 for item in saas_result["revise_color_pairs"]))
            self.assertTrue(all(item["normal_text_aa"] == "pass" for item in academic_result["color_seed"]))
            self.assertTrue(all(source["file"].startswith("data/") for source in saas_result["sources"]))

    def test_search_and_empty_result_are_explicit(self):
        with tempfile.TemporaryDirectory() as temporary:
            cwd = pathlib.Path(temporary)
            style = self.invoke(COMPETENCY, "search", "styles", "editorial magazine", cwd=cwd)
            empty = self.invoke(COMPETENCY, "draft", "qzxwplmnvkjht", cwd=cwd)

            self.assertEqual(style.returncode, 0, style.stderr)
            self.assertEqual(json.loads(style.stdout)["results"][0]["name"], "Editorial Grid / Magazine")
            self.assertEqual(empty.returncode, 1, empty.stderr)
            self.assertEqual(json.loads(empty.stdout)["status"], "no_match")

    def test_invalid_query_and_missing_resource_fail_closed(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary)
            empty_query = self.invoke(COMPETENCY, "draft", "the and of", cwd=root)
            self.assertEqual(empty_query.returncode, 2)
            self.assertIn("query must contain", empty_query.stderr)

            copy = root / "competencies"
            shutil.copytree(COMPETENCY, copy)
            (copy / "design-library" / "data" / "colors.csv").unlink()
            result = self.invoke(copy, "draft", "SaaS", cwd=root)
            self.assertEqual(result.returncode, 2)
            self.assertIn("Cannot use local design data", result.stderr)

    def test_draft_rejects_a_duplicate_csv_header_before_it_can_shadow_a_rule(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary)
            copy = root / "competencies"
            shutil.copytree(COMPETENCY, copy)
            catalog = copy / "design-library" / "data" / "ui-reasoning.csv"
            with catalog.open(encoding="utf-8-sig", newline="") as handle:
                header, *records = csv.reader(handle)
            index = header.index("Decision_Rules")
            header.insert(index, "Decision_Rules")
            for row in records:
                row.insert(index, '{"must_have":["unknown:example"]}')
            with catalog.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow(header)
                writer.writerows(records)

            result = self.invoke(copy, "draft", "SaaS (General)", cwd=root)
            self.assertEqual(result.returncode, 2, result.stdout)
            self.assertEqual(result.stdout, "")
            self.assertIn("Duplicate column header in ui-reasoning.csv", result.stderr)

    def test_draft_rejects_duplicate_decision_rule_keys(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary)
            copy = root / "competencies"
            shutil.copytree(COMPETENCY, copy)
            catalog = copy / "design-library" / "data" / "ui-reasoning.csv"
            with catalog.open(encoding="utf-8-sig", newline="") as handle:
                reader = csv.DictReader(handle)
                fields = reader.fieldnames
                records = list(reader)
            product = next(row for row in records if row["UI_Category"] == "SaaS (General)")
            product["Decision_Rules"] = (
                '{"if_mobile":["unknown:example"],"if_mobile":["constraint:a"]}'
            )
            with catalog.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                writer.writerows(records)

            result = self.invoke(copy, "draft", "SaaS (General)", cwd=root)
            self.assertEqual(result.returncode, 2, result.stdout)
            self.assertEqual(result.stdout, "")
            self.assertIn("Duplicate decision rule key 'if_mobile'", result.stderr)

    def test_draft_rejects_invalid_rules_even_for_inactive_contexts(self):
        invalid_rules = (
            ({"must_have": ["style:bad identifier"]}, "Invalid style decision rule value"),
            ({"if_mobile": ["style:no-such-style"]}, "Unknown or inactive decision rule style"),
            ({"if_mobile": ["constraint:"]}, "Invalid constraint decision rule value"),
            ({"if_mobile": ["unknown:example"]}, "Unknown decision rule action"),
            ({"if_unrecognized": ["constraint:add-summary"]}, "Unknown decision rule key"),
            ({"if_mobile": "constraint:add-summary"}, "Expected decision rule actions in a list"),
        )
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary)
            copy = root / "competencies"
            shutil.copytree(COMPETENCY, copy)
            catalog = copy / "design-library" / "data" / "ui-reasoning.csv"
            with catalog.open(encoding="utf-8-sig", newline="") as handle:
                reader = csv.DictReader(handle)
                fields = reader.fieldnames
                records = list(reader)
            product = next(row for row in records if row["UI_Category"] == "SaaS (General)")

            for rules, diagnostic in invalid_rules:
                with self.subTest(rules=rules):
                    product["Decision_Rules"] = json.dumps(rules)
                    with catalog.open("w", encoding="utf-8", newline="") as handle:
                        writer = csv.DictWriter(handle, fieldnames=fields)
                        writer.writeheader()
                        writer.writerows(records)
                    result = self.invoke(copy, "draft", "SaaS (General)", cwd=root)
                    self.assertEqual(result.returncode, 2, result.stdout)
                    self.assertEqual(result.stdout, "")
                    self.assertIn(diagnostic, result.stderr)


if __name__ == "__main__":
    unittest.main()
