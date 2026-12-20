import copy
import json
import unittest
from pathlib import Path

from tools.portable_semantics import validate_selector
from tools.validate import validate_manifest

ROOT = Path(__file__).resolve().parents[1]


class ReviewRegressionTests(unittest.TestCase):
    def test_decoded_svg_attributes_are_geometry_only(self):
        target = {"source": "urn:opb:spread:s1", "selector": {
            "type": "SvgSelector", "value": '<svg viewBox="0 0 100 100"><rect fill="&#117;rl(https://example.org/a.svg#p)" width="2" height="2"/></svg>'}}
        with self.assertRaises(ValueError):
            validate_selector(target, {"s1"}, set())

    def test_older_supported_versions_validate_new_fields(self):
        doc = json.loads((ROOT / "examples/minimal-book/manifest.json").read_text(encoding="utf-8"))
        for version in ("0.5.0-draft", "0.5.1-draft"):
            with self.subTest(version=version):
                data = copy.deepcopy(doc)
                data["spec_version"] = data["min_compatible_spec_version"] = version
                data["spreads"][0]["layers"][1]["text_document"] = {"version": 1, "html": "<script>bad()</script>"}
                self.assertTrue(validate_manifest(data))

    def test_malformed_html_declaration_returns_errors(self):
        doc = json.loads((ROOT / "examples/minimal-book/manifest.json").read_text(encoding="utf-8"))
        doc["spreads"][0]["layers"][1]["text_document"] = {"version": 1, "html": "<![foo]>"}
        self.assertTrue(validate_manifest(doc))

    def test_invalid_containers_return_errors(self):
        doc = json.loads((ROOT / "examples/minimal-book/manifest.json").read_text(encoding="utf-8"))
        doc["spreads"][0]["layers"] = None
        doc["assets"] = None
        self.assertTrue(validate_manifest(doc))
