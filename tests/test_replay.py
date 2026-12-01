import unittest

import replay_oracle as R
from common import ROOT, load_cases


class ReplayTest(unittest.TestCase):
    def test_mcnemar_one_sided(self):
        self.assertEqual(R.mcnemar_one_sided(0, 0), 1.0)
        self.assertAlmostEqual(R.mcnemar_one_sided(5, 0), 1 / 32)
        self.assertAlmostEqual(R.mcnemar_one_sided(3, 3), 0.65625)

    def test_wilson_bounds(self):
        lo, hi = R.wilson(0, 20)
        self.assertEqual(lo, 0.0)
        self.assertLess(hi, 0.2)
        lo, hi = R.wilson(10, 20)
        self.assertLess(lo, 0.5)
        self.assertGreater(hi, 0.5)

    def test_versions_differ_only_in_rules(self):
        case = load_cases(ROOT / "cases/v1")[0]
        old = R.answer_prompt(case, [], "What is the rent?", "old")
        new = R.answer_prompt(case, [], "What is the rent?", "new")
        self.assertNotEqual(old, new)
        self.assertIn("Do not invent anything that removes", new)
        self.assertNotIn("Do not invent anything that removes", old)
        self.assertIn("What is the rent?", R.check_prompt(case, [], "What is the rent?", "It is fine."))


if __name__ == "__main__":
    unittest.main()
