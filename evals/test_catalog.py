import json
import unittest

from tools.check_catalog import ROOT, check_required_outcomes, check_skills, pattern_names


class RequiredFixtureTest(unittest.TestCase):
    def setUp(self):
        examples = ROOT / "examples"
        self.rows = list(map(json.loads, (examples / "decision-fixtures.jsonl").read_text().splitlines()))
        self.required = json.loads((examples / "required-fixture-outcomes.json").read_text())

    def test_current_baseline(self):
        check_required_outcomes(self.rows, self.required)

    def test_lost_response_retry_cannot_disappear(self):
        rows = [row for row in self.rows if row["id"] != "g2-timeout-retry"]
        with self.assertRaisesRegex(SystemExit, "Missing required.*g2-timeout-retry"):
            check_required_outcomes(rows, self.required)

    def test_lost_response_retry_outcome_cannot_change(self):
        row = next(row for row in self.rows if row["id"] == "g2-timeout-retry")
        row["expected"] = "start_new_retry"
        with self.assertRaisesRegex(SystemExit, "Changed required.*g2-timeout-retry"):
            check_required_outcomes(self.rows, self.required)


class SkillLayoutTest(unittest.TestCase):
    def test_three_skills_with_trees_and_links(self):
        check_skills()

    def test_selector_keeps_six_patterns(self):
        names = pattern_names()
        self.assertEqual(len(names), 6)
        self.assertIn("selective route", names)
