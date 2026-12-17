import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/eval_skill.py"


class EvalTest(unittest.TestCase):
    def setUp(self):
        lines = (ROOT / "evals/cases.jsonl").read_text().splitlines()
        self.rows = {c["id"]: {"id": c["id"], "answer": c["expected"]}
                     for c in map(json.loads, lines)}

    def score(self, rows):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "answers.jsonl"
            path.write_text("\n".join(map(json.dumps, rows)))
            return subprocess.run([sys.executable, SCRIPT, path], capture_output=True, text=True)

    def test_export(self):
        output = subprocess.check_output([sys.executable, SCRIPT], text=True)
        prompts = list(map(json.loads, output.splitlines()))
        self.assertEqual(list(self.rows), [p["id"] for p in prompts])
        self.assertTrue(all(set(p) == {"id", "prompt"} for p in prompts))

    def test_reference(self):
        self.assertEqual(self.score(self.rows.values()).returncode, 0)

    def test_regressions(self):
        self.rows["cost"]["answer"]["monthly_usd"] = 2.10
        self.rows["leakage"]["answer"]["tune_on"] = "test"
        self.rows["screen"]["answer"]["override"] = 0
        del self.rows["scope"]
        result = self.score(self.rows.values())
        self.assertEqual(result.returncode, 1)
        for key in ("cost", "leakage", "screen", "scope"):
            self.assertIn("FAIL " + key, result.stdout)

    def test_bad_ids(self):
        for extra in (self.rows["cost"], {"id": "unknown"}):
            self.assertEqual(self.score([*self.rows.values(), extra]).returncode, 2)
