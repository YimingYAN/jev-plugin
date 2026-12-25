"""Exercise the actual packaged example with synthetic inputs only."""
from pathlib import Path
import unittest
from unittest.mock import Mock

SKILL = Path(__file__).resolve().parents[1] / "plugins/jev-use-case/skills/jev-use-case"
DOC = SKILL / "references/api.md"


class Example(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.example = {}
        source = DOC.read_text().split("```python\n")[1].split("```")[0]
        exec(compile(source, str(DOC), "exec"), cls.example)

    def setUp(self):
        self.record = {"events": ["double_charge"], "document": "SECRET", "approved": True}
        self.out = self.example["mock_post"](None, None)
        self.post = Mock(return_value=self.out)
        self.team = self.out["answers"]["team"]

    def decide(self, approved=True):
        return self.example["suggest"](self.record, self.post, approved=approved)

    def test_single_call_allowlist_and_pinned_model(self):
        self.assertEqual(self.decide(), "billing")
        self.post.assert_called_once()
        url, body = self.post.call_args.args
        self.assertEqual(url, "https://api.typesafe.ai/v1/systemone")
        self.assertEqual(body["model"], "jev-1.16.0")
        self.assertEqual(body["state"], {"events": ["double_charge"]})
        self.assertNotIn("SECRET", str(body))
        questions = body["questions"]
        self.assertEqual(set(questions), {"risk", "fits", "team"})
        self.assertEqual(questions["risk"]["type"], "noul")
        self.assertEqual(questions["fits"]["type"], "noul")
        self.assertEqual(questions["team"]["type"], "choice")
        self.assertEqual(set(questions["team"]["criteria"]), set(self.team["probabilities"]))

    def test_local_approval_and_input(self):
        for flag in (False, None, 1, "yes"):
            self.assertEqual(self.decide(flag), "review")
        for events in ([], ["new_device"] * 5, "document", ["login_failed", "SECRET"], [{}]):
            self.record["events"] = events
            self.assertEqual(self.decide(), "review")
        self.post.assert_not_called()

    def test_choice_binary_and_multiway(self):
        for shares, confidence, expected in [
            ([.51, .49], .95, "review"),
            ([.51, .49], .02, "review"),
            ([.90, .10], .80, "billing"),
            ([.90, .06, .04], .85, "billing"),
            ([.51, .25, .24], .95, "review"),
            ([.89, .11], .78, "review"),
        ]:
            with self.subTest(shares=shares, confidence=confidence):
                options = dict(zip(["billing", "access", "orders"], shares))
                self.team.update(probabilities=options, confidence=confidence)
                self.assertEqual(self.example["winner"](self.team, options), expected)

    def test_mixed_error_and_timeout(self):
        self.out["error"] = "partial response"
        self.assertEqual(self.decide(), "review")
        self.post.side_effect = TimeoutError
        self.assertEqual(self.decide(), "review")
        self.assertEqual(self.post.call_count, 2)

    def test_noul_gates(self):
        for key, good, bad in (("risk", .02, (.1, .99)), ("fits", .97, (.69, .2, 0))):
            with self.subTest(key=key):
                for answer in (None, {}, {"type": "choice", "noul": good},
                               *({"type": "noul", "noul": v}
                                 for v in (*bad, False, -1, float("nan")))):
                    self.out["answers"][key] = answer
                    self.assertEqual(self.decide(), "review")
                del self.out["answers"][key]
                self.assertEqual(self.decide(), "review")
                self.out["answers"][key] = {"type": "noul", "noul": good}
                self.assertEqual(self.decide(), "billing")

    def test_invalid_choice(self):
        for change in ({"type": "score"}, {"choice": "unknown"}, {"choice": "access"},
                       {"confidence": True}, {"probabilities": {"billing": 1}},
                       {"probabilities": {"billing": .92, "access": .1}},
                       {"probabilities": {"billing": .92, "access": .04, "other": .04}},
                       {"probabilities": {"billing": 1.1, "access": -.1}}):
            self.out["answers"]["team"] = {**self.team, **change}
            self.assertEqual(self.decide(), "review")
        del self.out["answers"]["team"]
        self.assertEqual(self.decide(), "review")

    def test_no_fit_overrides_a_confident_choice(self):
        self.team.update(confidence=.98, probabilities={"billing": .99, "access": .01})
        self.assertEqual(self.decide(), "billing")
        self.out["answers"]["fits"]["noul"] = .2
        self.assertEqual(self.decide(), "review")
