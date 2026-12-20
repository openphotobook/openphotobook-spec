import subprocess
import sys
import tempfile
import unittest
import json
import shutil
from pathlib import Path
from unittest.mock import patch

from tools import build_site

ROOT = Path(__file__).resolve().parents[1]


class SiteTests(unittest.TestCase):
    def make_source(self, root, entries):
        for name in (*build_site.FILES, "README.md"):
            target = root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)
        assets = root / "assets"
        (assets / "brand").mkdir(parents=True)
        (assets / "brand/logo.svg").write_text("<svg></svg>", encoding="utf-8")
        (assets / "brand/private.svg").write_text("<svg></svg>", encoding="utf-8")
        (assets / "public-assets.json").write_text(json.dumps(entries), encoding="utf-8")

    def test_only_approved_assets_are_published_at_current_and_versioned_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, output = Path(tmp) / "source", Path(tmp) / "output"
            self.make_source(root, ["assets/brand/logo.svg"])
            with patch.object(build_site, "ROOT", root):
                build_site.build(output)
            for base in (output, output / ("v" + build_site.current_version(ROOT))):
                self.assertEqual((base / "assets/brand/logo.svg").read_text(encoding="utf-8"), "<svg></svg>")
                self.assertFalse((base / "assets/brand/private.svg").exists())

    def test_rejects_unsafe_or_non_image_asset_paths(self):
        for entry in ("../secret.svg", "assets/brand/../../README.md", "assets/brand/private.txt", "assets/brand\\logo.svg"):
            with self.subTest(entry=entry), tempfile.TemporaryDirectory() as tmp:
                root, output = Path(tmp) / "source", Path(tmp) / "output"
                self.make_source(root, [entry])
                with patch.object(build_site, "ROOT", root), self.assertRaises(ValueError):
                    build_site.build(output)

    def test_build_contains_versioned_contract_and_app_card(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, "tools/build_site.py", "--output", tmp], cwd=ROOT, check=True)
            output = Path(tmp)
            page = (output / "index.html").read_text(encoding="utf-8")
            self.assertIn("FlipForge", page)
            self.assertIn("https://buymeacoffee.com/flipforge", page)
            self.assertIn("https://www.flipforge.de", page)
            self.assertIn("https://discord.gg/UHc9YkBTYt", page)
            self.assertIn(("v" + build_site.current_version(ROOT) + "/"), page)
            self.assertTrue((output / ("v" + build_site.current_version(ROOT) + "/schemas/openphotobook.schema.json")).is_file())
            self.assertTrue((output / ("v" + build_site.current_version(ROOT) + "/spec/format-overview.html")).is_file())
            self.assertTrue((output / ("v" + build_site.current_version(ROOT) + "/examples/minimal-book/manifest.json")).is_file())

class BmacBrandTests(unittest.TestCase):
    def test_published_support_link_uses_official_button(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, "tools/build_site.py", "--output", tmp], cwd=ROOT, check=True)
            output = Path(tmp)
            for base in (output, output / ("v" + build_site.current_version(ROOT))):
                page = (base / "index.html").read_text(encoding="utf-8")
                self.assertIn("bmc-button.svg", page)
                self.assertIn("https://buymeacoffee.com/flipforge", page)
                self.assertIn("#ffdd00", (base / "assets/brand/bmc-button.svg").read_text(encoding="utf-8").lower())
