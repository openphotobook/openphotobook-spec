import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class SiteTests(unittest.TestCase):
    def test_build_contains_versioned_contract_and_app_card(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, "tools/build_site.py", "--output", tmp], cwd=ROOT, check=True)
            output = Path(tmp)
            page = (output / "index.html").read_text(encoding="utf-8")
            self.assertIn("FlipForge", page)
            self.assertIn("https://www.flipforge.de", page)
            self.assertIn("https://discord.gg/UHc9YkBTYt", page)
            self.assertIn("v0.5.0-draft/", page)
            self.assertTrue((output / "v0.5.0-draft/schemas/openphotobook.schema.json").is_file())
            self.assertTrue((output / "v0.5.0-draft/spec/format-overview.html").is_file())
            self.assertTrue((output / "v0.5.0-draft/examples/minimal-book/manifest.json").is_file())
