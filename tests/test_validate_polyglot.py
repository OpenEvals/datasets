import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

from tools.validate_polyglot import validate


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "polyglot_battlemode/examples/synthetic.json"


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_synthetic_example_is_valid(self):
        self.assertEqual(validate(self.data), [])

    def test_duplicate_ids_are_rejected(self):
        self.data["comparisons"].append(copy.deepcopy(self.data["comparisons"][0]))
        self.assertTrue(any("duplicate" in error for error in validate(self.data)))

    def test_missing_rating_is_not_unrecorded(self):
        del self.data["comparisons"][0]["responses"]["a"]["ratings"]["script_accuracy"]
        self.assertTrue(any("script_accuracy: required" in error for error in validate(self.data)))

    def test_invalid_values_are_rejected(self):
        comparison = self.data["comparisons"][0]
        comparison["preference"] = "tie"
        comparison["responses"]["b"]["ratings"]["accuracy"] = "maybe"
        errors = validate(self.data)
        self.assertTrue(any(".preference" in error for error in errors))
        self.assertTrue(any(".ratings.accuracy" in error for error in errors))

    def test_wrong_types_do_not_crash(self):
        self.data["comparisons"].extend([None, {"responses": []}])
        self.assertGreaterEqual(len(validate(self.data)), 2)

    def test_cli_success_and_failure(self):
        command = [sys.executable, str(ROOT / "tools/validate_polyglot.py")]
        good = subprocess.run(command + [str(EXAMPLE)], capture_output=True, text=True)
        self.assertEqual(good.returncode, 0, good.stderr)
        bad = subprocess.run(command + [str(ROOT / "nonexistent.json")], capture_output=True, text=True)
        self.assertNotEqual(bad.returncode, 0)
        self.assertTrue(bad.stderr)


if __name__ == "__main__":
    unittest.main()
