import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


class CropContractTests(unittest.TestCase):
    def test_crop_bounds(self):
        schema = json.loads((ROOT / "schemas" / "openphotobook.schema.json").read_text(encoding="utf-8"))
        crop = schema["$defs"]["layer"]["properties"]["crop"]
        validator = Draft202012Validator(crop)
        self.assertTrue(validator.is_valid({"x": -1, "y": 1, "scale": 5}))
        for invalid in ({"x": 2, "y": 0, "scale": 1}, {"x": 0, "y": 0, "scale": 0},
                        {"x": 0, "y": 0}, {"x": 0, "y": 0, "scale": 1, "other": 1}):
            with self.subTest(invalid=invalid):
                self.assertFalse(validator.is_valid(invalid))
