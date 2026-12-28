"""Ensure restoring the table cap makes the AlarmText contract test fail."""
import os
from pathlib import Path
import subprocess
import sys
import unittest

SOURCE_ROOT = Path(__file__).resolve().parents[1]


class AlarmTextMutationTests(unittest.TestCase):
    def test_4000_unit_truncation_is_caught(self):
        result = subprocess.run(
            [sys.executable, str(SOURCE_ROOT / "tests/mutate_alarm_text.py")],
            capture_output=True,
            text=True,
            timeout=60,
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("mutation FAIL: test_table_transform_preserves_the_source_field", result.stdout)
        self.assertIn("ALARM_TEXT:table-limit", result.stdout)
        print(result.stdout, end="")


if __name__ == "__main__":
    unittest.main()
