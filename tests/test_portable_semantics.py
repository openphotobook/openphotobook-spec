import copy
import json
import unittest
from pathlib import Path

from tools.portable_semantics import book_jsonld, validate_portable

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples/minimal-book/manifest.json"


class PortableSemanticsTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_example_and_jsonld(self):
        self.assertEqual(validate_portable(self.data), [])
        result = book_jsonld(self.data)
        self.assertEqual(result["creator"], ["Example Studio"])
        self.assertEqual(result["@context"]["title"], "dcterms:title")
        self.assertEqual(json.loads(json.dumps(result)), result)

    def test_reject_unsafe_and_dangling_content(self):
        for field, value in (
            ("text_document", {"version": 1, "html": "<p onclick='x'>hello</p>"}),
            ("text_document", {"version": 1, "html": "<script>bad()</script>"}),
            ("action", {"type": "external_url", "url": "javascript:bad()", "label": "Link"}),
            ("action", {"type": "internal_spread", "target_spread_id": "missing", "label": "Go"}),
            ("accessibility", {"caption_tracks": [{"path": "../bad.vtt", "language": "de"}]}),
            ("annotation_target", {"source": "urn:opb:asset:missing", "selector": {
                "type": "FragmentSelector", "value": "xywh=percent:0,0,10,10"}}),
            ("annotation_target", {"source": "urn:opb:spread:spread-001", "selector": {
                "type": "SvgSelector", "value": '<svg viewBox="0 0 100 100"><script>bad()</script></svg>'}}),
            ("pct_bounds", {"x": 90, "y": 0, "width": 20, "height": 5}),
        ):
            with self.subTest(field=field, value=value):
                data = copy.deepcopy(self.data)
                data["spreads"][0]["layers"][0][field] = value
                self.assertTrue(validate_portable(data))

    def test_unknown_actions_and_extensions_are_inert(self):
        self.data["spreads"][0]["layers"][0]["action"] = {"type": "vendor_action", "data": {"v": 1}}
        self.data["extensions"] = {"example": {"future": [1, 2]}}
        self.assertEqual(validate_portable(self.data), [])
        self.assertEqual(json.loads(json.dumps(self.data))["extensions"], self.data["extensions"])


if __name__ == "__main__":
    unittest.main()
