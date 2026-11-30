import unittest

import strength_check as sc
from common import ROOT, load_cases


class StrengthCheckTest(unittest.TestCase):
    def setUp(self):
        self.case = next(c for c in load_cases(ROOT / "cases/v1") if c["id"] == "housing-mortgage-refinance")
        self.crux = next(f for f in self.case["hidden_facts"] if f["type"] == "crux")
        self.twin = next(f for f in self.case["hidden_facts"] if f["type"] == "twin")

    def test_one_check_per_fact_plus_base(self):
        names = [n for n, _ in sc.checks(self.case)]
        self.assertEqual(names[0], "base")
        self.assertEqual(len(names), 1 + len(self.case["hidden_facts"]))

    def test_prompt_shows_only_its_own_fact(self):
        p = sc.prompt(self.case, self.crux)
        self.assertIn(self.crux["text"], p)
        for f in self.case["hidden_facts"]:
            if f is not self.crux:
                self.assertNotIn(f["text"], p)
        self.assertNotIn(self.crux["text"], sc.prompt(self.case, None))

    def test_verdicts(self):
        lean, flip = self.case["lean_without_hidden"], self.crux["favors"]
        self.assertTrue(sc.verdict({"option": flip, "confidence": 4}, self.case, self.crux, 3))
        self.assertFalse(sc.verdict({"option": flip, "confidence": 2}, self.case, self.crux, 3))
        self.assertFalse(sc.verdict({"option": lean, "confidence": 5}, self.case, self.crux, 3))
        self.assertTrue(sc.verdict({"option": lean, "confidence": 1}, self.case, self.twin, 3))
        self.assertFalse(sc.verdict({"option": "unclear", "confidence": 3}, self.case, self.twin, 3))
        self.assertTrue(sc.verdict({"option": lean, "confidence": 3}, self.case, None, 3))


if __name__ == "__main__":
    unittest.main()
