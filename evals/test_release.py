import re
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.release import PLUGIN, build_archive, notes, version


class ReleaseTest(unittest.TestCase):
    def test_version_has_notes(self):
        self.assertRegex(version(), r"^\d+\.\d+\.\d+$")
        self.assertTrue(notes(version()).strip())

    def test_changelog_has_a_section_for_the_version(self):
        changelog = (PLUGIN.parents[1] / "CHANGELOG.md").read_text()
        self.assertTrue(re.search(rf"^## {re.escape(version())}( |$)", changelog, re.M))

    def test_unknown_version_has_no_notes(self):
        with self.assertRaisesRegex(SystemExit, "No notes for 0.0.0"):
            notes("0.0.0")

    def test_archive_holds_the_installed_plugin_and_is_repeatable(self):
        with tempfile.TemporaryDirectory() as tmp:
            first, second = Path(tmp, "a.zip"), Path(tmp, "b.zip")
            count = build_archive(first)
            build_archive(second)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            names = zipfile.ZipFile(first).namelist()
        self.assertEqual(count, len(names))
        self.assertIn("jev-use-case/.claude-plugin/plugin.json", names)
        for skill in ("jev-use-case", "decision-model-selector", "decision-pattern-selector"):
            self.assertIn(f"jev-use-case/skills/{skill}/SKILL.md", names)
        self.assertTrue(all(name.startswith("jev-use-case/") for name in names))

    def test_archive_can_be_built_from_another_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            other = Path(tmp, "tagged/plugins/jev-use-case")
            (other / ".claude-plugin").mkdir(parents=True)
            (other / ".claude-plugin/plugin.json").write_text('{"version": "9.9.9"}')
            (other / "__pycache__").mkdir()
            (other / "__pycache__/x.pyc").write_text("skip me")
            self.assertEqual(version(other), "9.9.9")
            self.assertEqual(build_archive(Path(tmp, "c.zip"), other), 1)
            self.assertEqual(zipfile.ZipFile(Path(tmp, "c.zip")).namelist(), ["jev-use-case/.claude-plugin/plugin.json"])
