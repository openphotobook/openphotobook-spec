import json
import re
import unittest
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]


class PublicationTests(unittest.TestCase):
    def test_application_directory(self):
        apps = json.loads((ROOT / "applications.json").read_text(encoding="utf-8"))
        self.assertTrue(apps)
        names = set()
        for app in apps:
            self.assertTrue(app["name"] and app["role"] and app["spec_version"])
            self.assertNotIn(app["name"].casefold(), names)
            names.add(app["name"].casefold())
            url = urlparse(app["homepage"])
            self.assertEqual(url.scheme, "https")
            self.assertTrue(url.hostname)
            evidence = Path(app["evidence"])
            self.assertFalse(evidence.is_absolute() or ".." in evidence.parts)
            self.assertTrue((ROOT / evidence).is_file())

    def test_versions_match_examples_and_schema(self):
        schema = json.loads((ROOT / "schemas/openphotobook.schema.json").read_text(encoding="utf-8"))
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        version = re.search(r"Current draft:\*\* `([^`]+)`", readme).group(1).removeprefix("v")
        self.assertRegex(version, schema["properties"]["spec_version"]["pattern"])
        for path in (ROOT / "examples").glob("*/manifest.json"):
            manifest = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["spec_version"], version)
        for app in json.loads((ROOT / "applications.json").read_text(encoding="utf-8")):
            # Applications may support an earlier specification draft.
            self.assertRegex(app["spec_version"], schema["properties"]["spec_version"]["pattern"])
            supported = re.match(r"(\d+)\.(\d+)\.(\d+)", app["spec_version"])
            current = re.match(r"(\d+)\.(\d+)\.(\d+)", version)
            self.assertLessEqual(tuple(map(int, supported.groups())), tuple(map(int, current.groups())))
