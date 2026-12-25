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


class OpenEndedCaseTest(unittest.TestCase):
    def test_each_case_has_prompt_outcome_and_checks(self):
        cases = sorted(path for path in (ROOT / "evals/cases").iterdir() if path.is_dir())
        self.assertGreaterEqual(len(cases), 4)
        for case in cases:
            with self.subTest(case=case.name):
                meta = (case / "case.yaml").read_text()
                self.assertIn(f"name: {case.name}\n", meta)
                self.assertIn("expected_outcome:", meta)
                settings, _, prompt = (case / "prompt.md").read_text().removeprefix("---\n").partition("\n---\n")
                self.assertIn("allowed_tools:", settings)
                self.assertTrue(prompt.strip())
                checks = sorted((case / "graders").glob("*.md"))
                self.assertGreaterEqual(len(checks), 5)
                for check in checks:
                    head, _, statement = check.read_text().removeprefix("---\n").partition("\n---\n")
                    self.assertIn("type: llm", head)
                    self.assertTrue(statement.strip(), check.name)
