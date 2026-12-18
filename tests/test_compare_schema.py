import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ComparisonTests(unittest.TestCase):
    def test_equal_and_different_schemas(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a.json", Path(tmp) / "b.json"
            a.write_text('{"a": 1, "b": 2}', encoding="utf-8")
            b.write_text('{"b": 2, "a": 1}', encoding="utf-8")
            command = [sys.executable, str(ROOT / "tools/compare_schema.py"), str(a), str(b)]
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
            b.write_text('{"a": 3}', encoding="utf-8")
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
