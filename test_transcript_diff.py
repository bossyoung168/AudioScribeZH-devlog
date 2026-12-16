import json
import subprocess
import sys
import unittest
from pathlib import Path

from transcript_diff import compare


class DiffTests(unittest.TestCase):
    def differences(self, a, b):
        return compare(a, b)["differences"]

    def test_punctuation_and_spacing(self):
        self.assertEqual(self.differences("先 等一下。", "先等一下！"), [])

    def test_negative_loss_and_insertion(self):
        for a, b in [("毋通入去", "入去"), ("開門", "不要開門")]:
            with self.subTest(a=a):
                row = self.differences(a, b)[0]
                self.assertEqual(row["kind"], "replace")
                self.assertIn("negation_review", row["flags"])

    def test_repeated_line_omission(self):
        row = self.differences("先等一下\n先等一下\n完成", "先等一下\n完成")[0]
        self.assertEqual(row["kind"], "delete")
        self.assertIn("repeat_count_review", row["flags"])
        self.assertEqual(row["reference_count"], 1)

    def test_number_change(self):
        self.assertIn("number_review", self.differences("等３０秒", "等１３秒")[0]["flags"])
        self.assertEqual(self.differences("等３０秒", "等30秒"), [])

    def test_numbers_not_collapsed(self):
        row = self.differences("量 1.5", "量 15")[0]
        self.assertIn("number_review", row["flags"])

    def test_insert_and_preserve_physical_line_number(self):
        row = self.differences("起點\n\n末行", "起點\n\n新增行\n末行")[0]
        self.assertEqual((row["kind"], row["revision_lines"]), ("insert", [3, 3]))

    def test_no_text_disclosed_by_default(self):
        self.assertNotIn("reference_text", self.differences("私下甲", "私下乙")[0])
        self.assertEqual(compare("甲", "乙", True)["differences"][0]["reference_text"], ["甲"])

    def test_empty_inputs(self):
        self.assertEqual(self.differences("", ""), [])
        self.assertEqual(self.differences("", "新增")[0]["kind"], "insert")

    def test_cli_synthetic_examples(self):
        root = Path(__file__).resolve().parent
        result = subprocess.run(
            [sys.executable, str(root / "transcript_diff.py"),
             str(root / "example-reference.txt"), str(root / "example-revision.txt")],
            capture_output=True, check=True, text=True,
        )
        rows = json.loads(result.stdout)["differences"]
        self.assertEqual([r["kind"] for r in rows], ["replace", "replace", "insert"])
        self.assertEqual([flag for r in rows for flag in r["flags"]],
                         ["negation_review", "number_review", "repeat_count_review"])
        self.assertEqual((rows[1]["reference_count"], rows[1]["revision_count"]), (2, 1))
        self.assertTrue(all("reference_text" not in r for r in rows))


if __name__ == "__main__":
    unittest.main()
