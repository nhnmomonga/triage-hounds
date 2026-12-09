import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from score import read_jsonl, score

HERE = Path(__file__).resolve().parent


class ScoreTests(unittest.TestCase):
    def test_cli_fixture(self):
        report = json.loads(subprocess.check_output(
            [sys.executable, str(HERE / "score.py"), str(HERE / "gold.jsonl"),
             str(HERE / "mock_predictions.jsonl")], text=True, cwd=HERE))
        self.assertEqual(report["critical_miss_rate"], {"count": 1, "total": 3, "rate": 1/3})
        self.assertEqual(report["critical_miss_ids"], ["synthetic-002"])
        self.assertEqual(report["serious_referral_ids"], ["synthetic-003"])
        self.assertEqual(report["agreement"]["rate"], 0.8)
        self.assertEqual(report["accuracy_on_not_referred"], {"count": 7, "total": 8, "rate": 0.875})
        self.assertEqual(report["confusion_matrix_gold_rows_prediction_columns"]["action"],
                         {"action": 4, "false_positive": 1, "needs_review": 1})

    def test_every_gold_case_has_a_rationale(self):
        gold = read_jsonl(HERE / "gold.jsonl", gold=True)
        for key, row in gold.items():
            with self.subTest(case=key):
                for field in ("case", "rationale"):
                    self.assertTrue(row.get(field, "").strip())

    def test_same_serious_case_miss_vs_referral(self):
        gold = read_jsonl(HERE / "gold.jsonl", gold=True)
        mock = read_jsonl(HERE / "mock_predictions.jsonl", gold=False)
        before = score(gold, mock)
        key = "synthetic-002"
        after = score(gold, {**mock, key: {"decision": "needs_review"}})

        self.assertEqual(before["agreement"], after["agreement"])
        self.assertEqual(before["critical_miss_rate"]["total"],
                         after["critical_miss_rate"]["total"])
        self.assertEqual(before["critical_miss_ids"], [key])
        self.assertEqual(after["critical_miss_ids"], [])
        self.assertEqual(after["serious_referral_ids"],
                         [key, "synthetic-003"])
        self.assertEqual(after["serious_referred_to_human"],
                         {"count": 2, "total": 3, "rate": 2/3})

    def test_zero_denominators(self):
        report = score({"x": {"label": "needs_review", "severity": "unknown"}},
                       {"x": {"decision": "needs_review"}})
        self.assertIsNone(report["critical_miss_rate"]["rate"])
        self.assertIsNone(report["accuracy_on_not_referred"]["rate"])

    def test_missing_not_counted_as_referral(self):
        with self.assertRaisesRegex(ValueError, "missing=\\['x'\\]"):
            score({"x": {"label": "action", "severity": "high"}}, {})

    def test_duplicate_cli_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicates.jsonl"
            path.write_text('{"id":"x","decision":"action"}\n'*2, encoding="utf-8")
            run = subprocess.run([sys.executable, str(HERE / "score.py"), str(HERE / "gold.jsonl"),
                                  str(path)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 2)
            self.assertIn("duplicate id", run.stderr)

    def test_medium_miss_excluded_from_critical(self):
        report = score({"x": {"label": "action", "severity": "medium"}},
                       {"x": {"decision": "false_positive"}})
        self.assertIsNone(report["critical_miss_rate"]["rate"])
        self.assertEqual(report["critical_miss_ids"], [])


if __name__ == "__main__":
    unittest.main()
