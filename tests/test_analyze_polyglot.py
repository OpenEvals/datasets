import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools.analyze_polyglot import render, summarize


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "polyglot_battlemode/examples/synthetic.json"
SCRIPT = ROOT / "tools/analyze_polyglot.py"


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_example_counts(self):
        summary = summarize(self.data)
        self.assertEqual(summary["comparisons"], 1)
        self.assertEqual(summary["unique_prompts"], 1)
        self.assertEqual(summary["languages"]["English"], 1)
        self.assertEqual(summary["preferences"]["a"], 1)
        self.assertEqual(summary["ratings"]["script_accuracy"]["missing"], 1)
        self.assertEqual(summary["models"]["example-model-a"]["wins"], 1)
        self.assertEqual(summary["models"]["example-model-b"]["decisive"], 1)
        self.assertEqual(summary["identical_net_scores"], 0)
        report = render(summary)
        self.assertIn("SYNTHETIC DATA", report)
        self.assertIn("| script_accuracy | 1 | 0 | 0 | 1 | 100.0% |", report)
        self.assertIn("| example-model-a | 1 | 1 | 1 | 100.0% |", report)

    def test_ties_repeated_prompts_and_no_decisive_appearances(self):
        second = copy.deepcopy(self.data["comparisons"][0])
        second["id"] = "synthetic-002"
        second["preference"] = "both_good"
        second["responses"]["a"]["model"] = "tie-only"
        second["responses"]["b"]["model"] = "tie-only"
        for response in second["responses"].values():
            response["ratings"]["accuracy"] = None
        self.data["comparisons"].append(second)
        summary = summarize(self.data)
        self.assertEqual(summary["unique_prompts"], 1)
        self.assertEqual(summary["models"]["tie-only"]["responses"], 2)
        self.assertEqual(summary["models"]["tie-only"]["decisive"], 0)
        self.assertIn("| tie-only | 2 | 0 | 0 | N/A |", render(summary))
        self.assertIn("| accuracy | 1 | 1 | 0 | 2 | 50.0% |", render(summary))

    def test_b_preference_and_same_model(self):
        comparison = self.data["comparisons"][0]
        comparison["preference"] = "b"
        comparison["responses"]["b"]["model"] = comparison["responses"]["a"]["model"]
        summary = summarize(self.data)
        model = summary["models"]["example-model-a"]
        self.assertEqual((model["responses"], model["wins"], model["decisive"]), (2, 1, 2))
        self.assertIn("| example-model-a | 2 | 1 | 2 | 50.0% |", render(summary))

    def test_all_missing_and_identical_net_scores(self):
        for response in self.data["comparisons"][0]["responses"].values():
            response["ratings"] = dict.fromkeys(response["ratings"])
        summary = summarize(self.data)
        self.assertEqual(summary["identical_net_scores"], 1)
        self.assertIn("| accuracy | 0 | 0 | 0 | 2 | N/A |", render(summary))
        self.assertIn("identical net scores: 1/1 (100.0%)", render(summary))

    def test_no_decisive_comparisons(self):
        self.data["comparisons"][0]["preference"] = "both_bad"
        report = render(summarize(self.data))
        self.assertIn("identical net scores: 0/0 (N/A)", report)
        self.assertIn("| example-model-a | 1 | 0 | 0 | N/A |", report)

    def test_report_escapes_names_and_non_synthetic_label(self):
        self.data["synthetic"] = False
        self.data["comparisons"][0]["language"] = "A|B\n<script>"
        report = render(summarize(self.data))
        self.assertIn("Non-synthetic input", report)
        self.assertIn("A&#124;B &lt;script&gt;", report)
        self.assertNotIn("<script>", report)

    def test_cli_valid_and_invalid(self):
        good = subprocess.run([sys.executable, str(SCRIPT), str(EXAMPLE)], capture_output=True, text=True)
        self.assertEqual(good.returncode, 0, good.stderr)
        self.assertIn("SYNTHETIC DATA", good.stdout)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.json"
            path.write_text('{"schema_version": "bad"}', encoding="utf-8")
            bad = subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True)
            self.assertNotEqual(bad.returncode, 0)
            self.assertEqual(bad.stdout, "")
            self.assertIn("$.schema_version", bad.stderr)
            path.write_text("{", encoding="utf-8")
            malformed = subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True)
            self.assertNotEqual(malformed.returncode, 0)
            self.assertEqual(malformed.stdout, "")


if __name__ == "__main__":
    unittest.main()
