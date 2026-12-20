"""Build a static, versioned specification preview for GitHub Pages."""

import argparse
import html
import io
import json
import re
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path
from urllib.parse import urlparse

import markdown

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "schemas/openphotobook.schema.json",
    "schemas/dcterms-context.jsonld",
    "spec/format-overview.md",
    "spec/interoperability.md",
    "examples/minimal-book/manifest.json",
    "examples/prepress-styled-book/manifest.json",
    "LICENSES/CC-BY-4.0.txt",
    "LICENSES/APACHE-2.0.txt",
    "applications.json",
)
STYLE = """body{font:16px/1.6 system-ui,sans-serif;max-width:70rem;margin:auto;padding:2rem;color:#17233a;background:#f7f8fb}a{color:#174bb8}a:focus-visible{outline:3px solid #174bb8}main,article{background:white;border:1px solid #d5dbe5;border-radius:12px;padding:1.5rem;margin:1rem 0}article{max-width:24rem}pre{overflow:auto}nav{display:flex;gap:1rem;flex-wrap:wrap}table{border-collapse:collapse}td,th{border:1px solid #d5dbe5;padding:.5rem}"""


def approved_assets(root):
    manifest = root / "assets/public-assets.json"
    if manifest.is_symlink() or manifest.parent.is_symlink():
        raise ValueError("Asset manifest must not be a symlink")
    entries = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(entries, list):
        raise ValueError("Public assets must be a list")
    seen = set()
    for name in entries:
        if (not isinstance(name, str) or not re.fullmatch(
                r"assets/(?:brand|social|website)/(?:[a-z0-9][a-z0-9._-]*/)*"
                r"[a-z0-9][a-z0-9._-]*\.(?:svg|png|jpe?g|webp|gif)", name)):
            raise ValueError(f"Invalid public asset path: {name!r}")
        source = root / name
        if (name in seen or not source.is_file() or source.is_symlink()
                or any(parent.is_symlink() for parent in source.parents if parent != root and root in parent.parents)
                or not source.resolve().is_relative_to(root.resolve())):
            raise ValueError(f"Missing, duplicate or unsafe public asset: {name}")
        seen.add(name)
    return entries


def document(title, body):
    return ("<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width, initial-scale=1'>"
            f"<title>{html.escape(title)}</title><style>{STYLE}</style></head>"
            f"<body><main>{body}</main></body></html>")


def landing(version, prefix, apps, support_button=True):
    cards = []
    for app in apps:
        url = urlparse(app["homepage"])
        if url.scheme != "https" or not url.hostname:
            raise ValueError("Application homepage must use HTTPS")
        cards.append(f"<article><h3>{html.escape(app['name'])}</h3>"
                     f"<p>{html.escape(app['role'])} · {html.escape(app['spec_version'])}</p>"
                     f"<a href='{html.escape(app['homepage'], quote=True)}'>Visit homepage</a></article>")
    body = ("<h1>OpenPhotobook</h1><p>An open, portable format for photobooks and interactive flipbooks.</p>"
            f"<p>Specification draft {html.escape(version)}</p><nav>"
            f"<a href='{prefix}spec/format-overview.html'>Format overview</a>"
            f"<a href='{prefix}spec/interoperability.html'>Interoperability</a>"
            f"<a href='{prefix}schemas/openphotobook.schema.json'>JSON Schema</a>"
            f"<a href='{prefix}examples/minimal-book/manifest.json'>Minimal example</a>"
            f"<a href='{prefix}examples/prepress-styled-book/manifest.json'>Prepress example</a></nav>"
            "<h2>Applications using OpenPhotobook</h2>" + "".join(cards) +
            "<p><a href='https://discord.gg/UHc9YkBTYt'>OpenPhotobook Discord</a></p>" +
            (f"<h2>Support development</h2><p>Voluntary support goes to FlipForge. It does not change the specification or its licensing.</p><p><a href='https://buymeacoffee.com/flipforge'><img src='{prefix}assets/brand/bmc-button.svg' alt='Buy FlipForge a coffee' width='160' height='45'></a></p>" if support_button else "") +
            f"<p>Licences · <a href='{prefix}LICENSES/CC-BY-4.0.txt'>CC BY 4.0</a> · "
            f"<a href='{prefix}LICENSES/APACHE-2.0.txt'>Apache-2.0</a></p>")
    return document("OpenPhotobook", body)


def current_version(root):
    readme = (root / "README.md").read_text(encoding="utf-8")
    match = re.search(r"Current draft:\*\* `([0-9A-Za-z.-]+)`", readme)
    if not match:
        raise ValueError("Current draft missing from README")
    return match.group(1).removeprefix("v")


def build(output, root=None):
    root = ROOT if root is None else root
    output = output.resolve()
    if output == root.resolve() or (output.exists() and any(output.iterdir())):
        raise ValueError("Output must be an empty directory outside the source root")
    version = current_version(root)
    assets = approved_assets(root)
    version_dir = output / f"v{version}"
    for name in FILES:
        if name == "schemas/dcterms-context.jsonld" and not (root / name).is_file():
            continue
        target = version_dir / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / name, target)
        if name.startswith("spec/") and name.endswith(".md"):
            content = markdown.markdown((root / name).read_text(encoding="utf-8"), extensions=["tables", "fenced_code"])
            content = content.replace('href="format-overview.md"', 'href="format-overview.html"')
            content = content.replace('href="interoperability.md"', 'href="interoperability.html"')
            target.with_suffix(".html").write_text(document(name, content), encoding="utf-8")
    for name in assets:
        for destination in (output / name, version_dir / name):
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / name, destination)
    apps = json.loads((root / "applications.json").read_text(encoding="utf-8"))
    support = "assets/brand/bmc-button.svg" in assets
    (version_dir / "index.html").write_text(landing(version, "", apps, support), encoding="utf-8")
    (output / "index.html").write_text(landing(version, f"v{version}/", apps, support), encoding="utf-8")


def add_published_versions(output, root=None):
    root = ROOT if root is None else root
    versions = json.loads((root / "published-versions.json").read_text(encoding="utf-8"))
    if (not isinstance(versions, list) or any(not isinstance(v, str) or not re.fullmatch(
            r"v\d+\.\d+\.\d+(?:-draft(?:\.\d+)?)?", v) for v in versions)
            or len(set(versions)) != len(versions)):
        raise ValueError("Published versions must be unique version tags")
    current = "v" + current_version(root)
    for tag in versions:
        ref = "refs/tags/" + tag
        subprocess.run(["git", "merge-base", "--is-ancestor", ref, "HEAD"], cwd=root, check=True)
        if tag == current:
            continue
        archive = subprocess.run(["git", "archive", "--format=tar", ref], cwd=root,
                                 check=True, capture_output=True).stdout
        with tempfile.TemporaryDirectory() as tmp:
            source, site = Path(tmp) / "source", Path(tmp) / "site"
            source.mkdir()
            with tarfile.open(fileobj=io.BytesIO(archive)) as files:
                files.extractall(source, filter="data")
            if "v" + current_version(source) != tag:
                raise ValueError(f"Version in tagged README does not match {tag}")
            build(site, root=source)
            shutil.copytree(site / tag, output / tag)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--include-history", action="store_true")
    args = parser.parse_args()
    build(args.output)
    if args.include_history:
        add_published_versions(args.output)
