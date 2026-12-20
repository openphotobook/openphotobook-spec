import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools import build_site


ROOT = Path(__file__).resolve().parents[1]


class SiteHistoryTests(unittest.TestCase):
    def test_published_version_uses_tagged_schema_after_current_version_changes(self):
        self.assertTrue(callable(getattr(build_site, "add_published_versions", None)))
        with tempfile.TemporaryDirectory() as tmp:
            root, output = Path(tmp) / "repo", Path(tmp) / "site"
            root.mkdir()
            for name in (*build_site.FILES, "README.md", "assets/public-assets.json"):
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, target)
            readme = root / "README.md"
            import re
            readme.write_text(re.sub(r"Current draft:\*\* `v[^\x60]+`", "Current draft:** `v0.5.1-draft`", readme.read_text(encoding="utf-8")), encoding="utf-8")
            (root / "assets/public-assets.json").write_text("[]", encoding="utf-8")
            (root / "schemas/openphotobook.schema.json").write_text('{"revision":"old"}', encoding="utf-8")
            def git(*args):
                subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)
            git("init")
            git("add", ".")
            git("-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-m", "old")
            git("tag", "v0.5.1-draft")
            readme = root / "README.md"
            readme.write_text(readme.read_text(encoding="utf-8").replace("Current draft:** `v0.5.1-draft`", "Current draft:** `v0.6.0-draft`"), encoding="utf-8")
            (root / "schemas/openphotobook.schema.json").write_text('{"revision":"new"}', encoding="utf-8")
            (root / "published-versions.json").write_text('["v0.5.1-draft"]', encoding="utf-8")
            git("add", ".")
            git("-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-m", "new")
            build_site.build(output, root=root)
            build_site.add_published_versions(output, root=root)
            self.assertEqual(json.loads((output / "v0.5.1-draft/schemas/openphotobook.schema.json").read_text())["revision"], "old")
            self.assertEqual(json.loads((output / "v0.6.0-draft/schemas/openphotobook.schema.json").read_text())["revision"], "new")

    def test_rejects_unsafe_version_names(self):
        self.assertTrue(callable(getattr(build_site, "add_published_versions", None)))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "published-versions.json").write_text('["../../outside"]', encoding="utf-8")
            with self.assertRaises(ValueError):
                build_site.add_published_versions(root / "site", root=root)
