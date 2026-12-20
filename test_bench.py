import json
import unittest
from pathlib import Path
from bench import CASES, score


class Checks(unittest.TestCase):
    def test_examples(self):
        for name in ("control", "discovery"):
            data = json.loads(Path(f"examples/{name}.json").read_text())
            self.assertTrue(score("packing", data)["proven_optimal"])

    def test_all_cases(self):
        answers = {
            "packing": [[6, 2, 2], [5, 3, 2]],
            "cutting": [[7, 5], [6, 3, 3], [4, 4, 4]],
            "batching": [[9, 6], [8, 7], [8, 4], [5, 5, 4], [4]],
        }
        for case, bins in answers.items():
            score(case, dict(bins=bins, mechanisms=["fixture"]))
        self.assertEqual(set(answers), set(CASES))

    def test_invalid(self):
        for bins in ([[6, 5], [3, 2, 2, 2]], [[6, 2], [5, 3, 2]],
                     [[6, 2, 2], [5, 3, 2], []], [[6.0, 2, 2], [5, 3, 2]]):
            with self.assertRaises(ValueError):
                score("packing", dict(bins=bins, mechanisms=["fixture"]))

    def test_greedy(self):
        result = score("packing", dict(bins=[[6, 3], [5, 2, 2], [2]], mechanisms=["FFD"]))
        self.assertFalse(result["proven_optimal"])

    def test_skill_layout(self):
        paths = list(Path("skills").glob("*/SKILL.md"))
        self.assertGreaterEqual(len(paths), 6)
        for path in paths:
            header = path.read_text().split("---\n")[1]
            self.assertIn(f"name: {path.parent.name}\n", header)
            self.assertIn("description: ", header)
