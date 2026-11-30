from __future__ import annotations

import json
import pathlib
import tempfile
import unittest

from xyn.competencies import CompetencyError, bundle_entry, read_resource


class CompetencyResourceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.temp.name)
        (self.root / "personas" / "p01" / "competencies" / "refs").mkdir(parents=True)
        (self.root / "personas" / "registry.json").write_text(
            json.dumps([{"id": "XYN-01", "profile": "p01"}]), encoding="utf-8"
        )
        (self.root / "personas" / "p01" / "competencies" / "SKILL.md").write_text(
            "# Local competency\n", encoding="utf-8"
        )
        (self.root / "personas" / "p01" / "competencies" / "refs" / "method.md").write_text(
            "method", encoding="utf-8"
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_loads_entry_and_nested_resource_from_source(self):
        self.assertEqual(read_resource(self.root, "XYN-01"), "# Local competency\n")
        self.assertEqual(read_resource(self.root, "XYN-01", "refs/method.md"), "method")

    def test_loads_distribution_copy_from_install_root(self):
        target = "codex"
        bundle = self.root / bundle_entry(target, "XYN-01")
        bundle.parent.mkdir(parents=True)
        bundle.write_text("# Packaged entry\n", encoding="utf-8")
        (bundle.parent / "refs").mkdir()
        (bundle.parent / "refs" / "method.md").write_text("packaged", encoding="utf-8")
        self.assertEqual(read_resource(self.root, "XYN-01", target=target), "# Packaged entry\n")
        self.assertEqual(read_resource(self.root, "XYN-01", "refs/method.md", target=target), "packaged")

    def test_rejects_noncanonical_ids_and_traversal(self):
        for persona_id, resource in (("../../etc", "SKILL.md"), ("XYN-99", "SKILL.md"), ("XYN-01", "../secret"), ("XYN-01", "C:/secret")):
            with self.subTest(persona_id=persona_id, resource=resource):
                with self.assertRaises(CompetencyError):
                    read_resource(self.root, persona_id, resource)

    def test_requires_entry_before_loading_nested_files(self):
        (self.root / "personas" / "p01" / "competencies" / "SKILL.md").unlink()
        with self.assertRaisesRegex(CompetencyError, "entry not found"):
            read_resource(self.root, "XYN-01", "refs/method.md")

    def test_rejects_missing_resources_and_invalid_registry_slug(self):
        with self.assertRaisesRegex(CompetencyError, "not found"):
            read_resource(self.root, "XYN-01", "missing.md")
        (self.root / "personas" / "registry.json").write_text(
            json.dumps([{"id": "XYN-01", "profile": "../escape"}]), encoding="utf-8"
        )
        with self.assertRaisesRegex(CompetencyError, "Invalid relative path"):
            read_resource(self.root, "XYN-01")

    @unittest.skipUnless(hasattr(pathlib.Path, "symlink_to"), "symlinks unsupported")
    def test_rejects_redirected_resource(self):
        entry = self.root / "personas" / "p01" / "competencies" / "SKILL.md"
        elsewhere = self.root / "outside.md"
        elsewhere.write_text("outside", encoding="utf-8")
        entry.unlink()
        try:
            entry.symlink_to(elsewhere)
        except OSError:
            self.skipTest("symlink creation unavailable")
        with self.assertRaisesRegex(CompetencyError, "redirected"):
            read_resource(self.root, "XYN-01")


if __name__ == "__main__":
    unittest.main()
