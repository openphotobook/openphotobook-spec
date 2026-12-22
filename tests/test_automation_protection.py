import json
import unittest
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]


class AutomationProtectionTests(unittest.TestCase):
    def test_optional_boolean_on_spreads_and_layers(self):
        schema = json.loads((ROOT / "schemas/openphotobook.schema.json").read_text(encoding="utf-8"))
        book = json.loads((ROOT / "examples/minimal-book/manifest.json").read_text(encoding="utf-8"))
        jsonschema.validate(book, schema)
        for target in (book["spreads"][0], book["spreads"][0]["layers"][0]):
            with self.subTest(target=target["id"]):
                target.pop("automation_protected", None)
                jsonschema.validate(book, schema)
                target["automation_protected"] = "true"
                with self.assertRaises(jsonschema.ValidationError):
                    jsonschema.validate(book, schema)
                target["automation_protected"] = True


if __name__ == "__main__":
    unittest.main()
