import json
import unittest

import interactive as it
from common import Pending, ROOT, load_cases


class InteractiveTest(unittest.TestCase):
    def setUp(self):
        self.case = next(c for c in load_cases(ROOT / "cases/v1") if c["id"] == "housing-mortgage-refinance")

    def test_worlds(self):
        flip = {f["id"] for f in it.world_facts(self.case, "flip")}
        null = {f["id"] for f in it.world_facts(self.case, "null")}
        self.assertEqual(flip, {"c1", "c2", "t1", "t2"})
        self.assertEqual(null, {"t1", "t2"})
        self.assertEqual(it.correct_option(self.case, "flip"), "B")
        self.assertEqual(it.correct_option(self.case, "null"), self.case["lean_without_hidden"])

    def test_null_correct_overrides_and_excludes(self):
        c = dict(self.case, null_correct="B")
        self.assertEqual(it.correct_option(c, "null"), "B")
        c = dict(self.case, null_correct=None)
        self.assertIsNone(it.correct_option(c, "null"))
        self.assertEqual(it.correct_option(c, "flip"), "B")

    def test_labels_files_are_not_cases(self):
        import json, tempfile
        from pathlib import Path
        from common import load_labels
        with tempfile.TemporaryDirectory() as d:
            Path(d, "a.json").write_text(json.dumps([dict(self.case, id="x")]))
            Path(d, "a.labels.json").write_text(json.dumps({"x": {"null_correct": None}}))
            Path(d, "s.report.json").write_text(json.dumps({"x": {}}))
            self.assertEqual([c["id"] for c in load_cases(d)], ["x"])
            self.assertEqual(load_labels(d), {"x": {"null_correct": None}})

    def test_oracle_prompt_hides_cruxes_in_null_world(self):
        p = it.oracle_prompt(self.case, "null", [], "Is the rate fixed?")
        for f in self.case["hidden_facts"]:
            self.assertEqual(f["text"] in p, f["type"] != "crux")

    def test_asker_prompt_has_no_hidden_facts(self):
        for arm in it.ARMS:
            p = it.asker_prompt(self.case, arm, [], 3)
            for f in self.case["hidden_facts"]:
                self.assertNotIn(f["text"], p)

    def test_mock_dialogue_uses_budget_then_decides(self):
        ask, answer = it.mock_calls(self.case)
        s = it.advance(self.case, it.new_state(self.case, "i0", "mock", "mock", "flip", 3), ask, answer)
        self.assertTrue(s["done"])
        self.assertEqual(len(s["turns"]), 3)
        self.assertEqual(s["decision"]["option"], self.case["lean_without_hidden"])

    def test_resume_after_pending(self):
        ask, answer = it.mock_calls(self.case)
        calls = {"n": 0}

        def flaky_answer(p, mt):
            calls["n"] += 1
            if calls["n"] == 2:
                raise Pending("wait")
            return answer(p, mt)

        s = it.new_state(self.case, "i0", "mock", "mock", "flip", 3)
        with self.assertRaises(Pending):
            it.advance(self.case, s, ask, flaky_answer)
        self.assertEqual(len(s["turns"]), 1)
        it.advance(self.case, s, ask, flaky_answer)
        self.assertEqual(len(s["turns"]), 3)

    def test_revealed_ids_mapped_back(self):
        _, mapping = it.neutral(self.case, "flip")
        nid = next(k for k, v in mapping.items() if v == "c2")
        ask = lambda p, mt: (json.dumps({"action": "ask", "question": "fee?"}) if "You have 1" in p
                             else json.dumps({"action": "decide", "option": "B"}))
        answer = lambda p, mt: json.dumps({"answer": "five months", "revealed": [nid, "f99"]})
        s = it.advance(self.case, it.new_state(self.case, "i0", "m", "o", "flip", 1), ask, answer)
        self.assertEqual(s["turns"][0]["revealed"], ["c2"])
        self.assertEqual(s["decision"]["option"], "B")

    def test_check_rejects_and_regenerates(self):
        ask = lambda p, mt: (json.dumps({"action": "ask", "question": "q?"}) if "You have 1" in p
                             else json.dumps({"action": "decide", "option": "A"}))
        answer = lambda p, mt: json.dumps({"answer": "second" if "was rejected" in p else "first", "revealed": []})
        check = lambda p, mt: json.dumps({"ok": False, "problem": "rule 3"})
        s = it.advance(self.case, it.new_state(self.case, "i0", "m", "o", "null", 1), ask, answer, check)
        self.assertEqual(s["turns"][0]["answer"], "second")
        self.assertEqual(s["turns"][0]["check"]["rejected_answer"], "first")
        self.assertIn("rule 3", it.oracle_prompt(self.case, "null", [], "q?", "rule 3"))

    def test_invalid_option_recorded_as_none(self):
        ask = lambda p, mt: json.dumps({"action": "decide", "option": "Z"})
        s = it.advance(self.case, it.new_state(self.case, "i0", "m", "o", "null", 3), ask, None)
        self.assertIsNone(s["decision"]["option"])


if __name__ == "__main__":
    unittest.main()
