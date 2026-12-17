"""Checks for the static OpenPhotobook landing page."""
from html.parser import HTMLParser
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        if tag == "a":
            self.links.append(dict(attrs).get("href"))


class SiteTests(unittest.TestCase):
    def test_support_and_specification_links(self):
        page = Page()
        page.feed((ROOT / "site/index.html").read_text(encoding="utf-8"))
        self.assertIn("https://buymeacoffee.com/flipforge", page.links)
        self.assertIn("https://github.com/openphotobook/openphotobook-spec", page.links)
        self.assertIn("main", page.tags)
        self.assertNotIn("script", page.tags)
        self.assertTrue((ROOT / "site/styles.css").is_file())
