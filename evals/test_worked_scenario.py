"""Run the packaged worked scenario's request and decision code offline."""
import json
from pathlib import Path
import unittest

DOC = (Path(__file__).resolve().parents[1]
       / "plugins/jev-use-case/skills/jev-use-case/references/worked-scenario.md")


def blocks(language):
    parts = DOC.read_text().split(f"```{language}\n")[1:]
    return [part.split("```")[0] for part in parts]


class WorkedScenario(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code = {}
        exec(compile(blocks("python")[0], str(DOC), "exec"), cls.code)
        cls.request = json.loads(blocks("json")[1])

    def setUp(self):
        self.facts = {"order_age_days": 5, "amount": 40, "refund_limit": 100}
        self.answers = {
            "queue": {"choice": "billing", "probabilities": {
                "billing": .93, "access": .03, "bug": .02, "how_to": .02}},
            "queue_fits": {"noul": .97},
            "unrecognised_charge": {"noul": .03},
            "asks_for_person": {"noul": .10},
            "refund_requested": {"noul": .95},
            "urgency": {"probabilities": {"0": .1, "1": .7, "2": .15, "3": .05}},
        }

    def decide(self):
        return self.code["decide"](self.facts, self.answers)

    def test_request_matches_the_decision_code(self):
        questions = self.request["questions"]
        self.assertEqual(self.request["model"], "jev-1.16.0")
        self.assertEqual(set(questions), set(self.answers))
        self.assertEqual({q["type"] for q in questions.values()}, {"choice", "noul", "score"})
        self.assertEqual(set(questions["queue"]["criteria"]),
                         set(self.answers["queue"]["probabilities"]))
        self.assertNotIn("other", questions["queue"]["criteria"])
        self.assertEqual(len(questions["urgency"]["criteria"]),
                         len(self.answers["urgency"]["probabilities"]))
        self.assertTrue(all("`ticket.text`" in q["instructions"] for q in questions.values()))

    def test_eligible_refund_and_route(self):
        self.assertEqual(self.decide(), ("refund_flow", "refund_requested_and_eligible", False))
        for fact, value in (("order_age_days", 31), ("amount", 101)):
            with self.subTest(fact=fact):
                facts = dict(self.facts)
                self.facts[fact] = value
                self.assertEqual(self.decide()[0], "billing")
                self.facts = facts
        self.answers["refund_requested"]["noul"] = .84
        self.assertEqual(self.decide(), ("billing", "queue", False))

    def test_gate_order(self):
        self.answers["asks_for_person"]["noul"] = .9
        self.assertEqual(self.decide()[:2], ("human", "asks_for_person"))
        self.answers["unrecognised_charge"]["noul"] = .3
        self.assertEqual(self.decide(), ("security_hold", "unrecognised_charge", True))

    def test_no_fit_and_uncertain_go_to_review(self):
        self.answers["queue_fits"]["noul"] = .5
        self.assertEqual(self.decide()[:2], ("review", "no_queue_fits"))
        self.answers["queue_fits"]["noul"] = .97
        self.answers["queue"]["probabilities"] = {
            "billing": .79, "access": .19, "bug": .01, "how_to": .01}
        self.assertEqual(self.decide()[:2], ("review", "queue_uncertain"))

    def test_priority_reads_the_boundary_not_the_mean(self):
        self.answers["urgency"]["probabilities"] = {"0": .4, "1": 0, "2": 0, "3": .6}
        self.assertTrue(self.decide()[2])
        self.answers["urgency"]["probabilities"] = {"0": 0, "1": .45, "2": .55, "3": 0}
        self.assertFalse(self.decide()[2])

    def test_provider_failure_is_not_an_answer(self):
        self.assertEqual(self.code["decide"](self.facts, None),
                         ("review", "provider_unavailable", False))


if __name__ == "__main__":
    unittest.main()
