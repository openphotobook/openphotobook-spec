"""Validation of the OpenPhotobook 0.6 portable semantics profile."""
from __future__ import annotations

import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

LANGUAGE = re.compile(r"[A-Za-z]{2,3}(?:-[A-Za-z]{4})?(?:-(?:[A-Za-z]{2}|[0-9]{3}))?\Z")
BLOCKS = {"p", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "ul", "ol", "li", "figcaption"}
INLINE = {"strong", "em", "a", "br"}
SOURCE = re.compile(r"urn:opb:(spread|asset):([A-Za-z0-9._~%\-]+)\Z")
FRAGMENT = re.compile(r"xywh=percent:(\d{1,3}),(\d{1,3}),(\d{1,3}),(\d{1,3})\Z")


def safe_url(value):
    if not isinstance(value, str) or any(c.isspace() for c in value):
        return False
    try:
        url = urlsplit(value)
        return url.scheme in {"http", "https"} and bool(url.hostname and "." in url.hostname) and not url.username and not url.password
    except ValueError:
        return False


def safe_track(path):
    return (isinstance(path, str) and len(path) <= 512 and path.lower().endswith(".vtt")
            and not any(c in path for c in "\\:%") and not path.startswith("/")
            and all(part not in {"", ".", ".."} for part in path.split("/"))
            and not any(ord(c) < 32 for c in path))


class TextFragment(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []

    def handle_starttag(self, tag, attrs):
        if tag not in BLOCKS | INLINE or len(self.stack) >= 32:
            raise ValueError("Unsupported text element or nesting")
        if tag == "li" and (not self.stack or self.stack[-1] not in {"ul", "ol"}):
            raise ValueError("List item outside list")
        if tag in BLOCKS and any(p in {"p", "h1", "h2", "h3", "h4", "h5", "h6", "a", "strong", "em"} for p in self.stack):
            raise ValueError("Block inside inline text")
        seen = set()
        for key, value in attrs:
            if key in seen or value is None:
                raise ValueError("Invalid text attribute")
            seen.add(key)
            if key == "lang" and LANGUAGE.fullmatch(value):
                continue
            if key == "dir" and value in {"ltr", "rtl", "auto"}:
                continue
            if tag == "a" and key == "href" and safe_url(value):
                continue
            raise ValueError("Unsafe text attribute")
        if tag == "a" and ("href" not in seen or "a" in self.stack):
            raise ValueError("Invalid text link")
        if tag != "br":
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag == "br":
            return
        if not self.stack or self.stack.pop() != tag:
            raise ValueError("Unbalanced text fragment")

    def handle_comment(self, data):
        raise ValueError("Comments are not allowed")

    def handle_decl(self, decl):
        raise ValueError("Declarations are not allowed")

    def unknown_decl(self, data):
        raise ValueError("Declarations are not allowed")

    def handle_pi(self, data):
        raise ValueError("Processing instructions are not allowed")


def validate_text(document):
    if not isinstance(document, dict) or document.get("version") != 1 or not isinstance(document.get("html"), str):
        raise ValueError("Invalid text document")
    html = document["html"]
    if len(html) > 100000 or "\0" in html:
        raise ValueError("Text exceeds size limit")
    parser = TextFragment()
    try:
        parser.feed(html)
        parser.close()
    except AssertionError as exc:
        raise ValueError("Malformed text declaration") from exc
    if parser.stack:
        raise ValueError("Unclosed text fragment")


def validate_selector(target, spreads, assets):
    if not isinstance(target, dict):
        raise ValueError("Invalid annotation target")
    source = target.get("source")
    match = SOURCE.fullmatch(source) if isinstance(source, str) else None
    if not match or re.search(r"%(?![0-9A-Fa-f]{2})", source):
        raise ValueError("Invalid annotation source")
    if unquote(match[2]) not in (spreads if match[1] == "spread" else assets):
        raise ValueError("Unknown annotation source")
    selector = target.get("selector", {})
    if not isinstance(selector, dict):
        raise ValueError("Invalid selector")
    value = selector.get("value")
    if not isinstance(value, str):
        raise ValueError("Invalid selector value")
    if selector.get("type") == "FragmentSelector":
        rect = FRAGMENT.fullmatch(value)
        if not rect:
            raise ValueError("Invalid media fragment")
        x, y, w, h = map(int, rect.groups())
        if not w or not h or x + w > 100 or y + h > 100:
            raise ValueError("Fragment outside target")
    elif selector.get("type") == "SvgSelector":
        if len(value) > 100000 or re.search(r"<!|<\?|url\s*\(|javascript\s*:", value, re.I):
            raise ValueError("Unsafe SVG selector")
        root = ET.fromstring(value)
        if root.tag.rsplit("}", 1)[-1] != "svg" or root.get("viewBox") != "0 0 100 100":
            raise ValueError("Invalid SVG viewport")
        geometry_attrs = {"viewBox", "width", "height", "x", "y", "x1", "y1", "x2", "y2",
                          "cx", "cy", "r", "rx", "ry", "d", "points", "id"}
        for node in root.iter():
            if node.tag.rsplit("}", 1)[-1] not in {"svg", "g", "path", "rect", "circle", "ellipse", "polygon", "polyline", "line"}:
                raise ValueError("Unsafe SVG element")
            for key, val in node.attrib.items():
                if key not in geometry_attrs or re.search(r"url\s*\(|javascript\s*:|[\\@]", val, re.I):
                    raise ValueError("Unsafe SVG attribute")
    else:
        raise ValueError("Unsupported selector")


def validate_portable(data):
    errors = []
    language = data.get("language")
    if language is not None and (not isinstance(language, str) or not LANGUAGE.fullmatch(language)):
        errors.append("Unsupported language tag.")
    book = data.get("book") or {}
    metadata = book.get("description_metadata") if isinstance(book, dict) else None
    if isinstance(metadata, dict) and metadata.get("license_url") is not None and not safe_url(metadata["license_url"]):
        errors.append("Invalid license URL.")
    spreads = data.get("spreads") or []
    spread_ids = {s["id"] for s in spreads if isinstance(s, dict) and isinstance(s.get("id"), str)}
    asset_list = data.get("assets") if isinstance(data.get("assets"), list) else []
    assets = {a["id"] for a in asset_list if isinstance(a, dict) and isinstance(a.get("id"), str) and a.get("media_kind", "photo") == "photo"}
    layers = {l["id"]: l.get("type") for s in spreads if isinstance(s, dict) and isinstance(s.get("layers"), list)
              for l in s["layers"] if isinstance(l, dict) and isinstance(l.get("id"), str)}
    for spread in spreads:
        if not isinstance(spread, dict):
            continue
        layer_list = spread.get("layers") if isinstance(spread.get("layers"), list) else []
        local = {l.get("id"): l.get("type") for l in layer_list if isinstance(l, dict) and isinstance(l.get("id"), str)}
        for layer in layer_list:
            if not isinstance(layer, dict):
                continue
            try:
                caption = layer.get("caption_of_layer_id")
                if caption is not None and (layer.get("type") != "text" or local.get(caption) not in {"photo", "image"}):
                    raise ValueError("Invalid caption reference")
                if layer.get("text_document") is not None:
                    validate_text(layer["text_document"])
                if layer.get("annotation_target") is not None:
                    validate_selector(layer["annotation_target"], spread_ids, assets)
                media = layer.get("accessibility") or {}
                if media.get("decorative") and media.get("alt_text"):
                    raise ValueError("Decorative media cannot have alternative text")
                for track in media.get("caption_tracks", []):
                    if not safe_track(track.get("path")) or not LANGUAGE.fullmatch(track.get("language", "")):
                        raise ValueError("Invalid caption track")
                action = layer.get("action") or {}
                kind = action.get("type")
                if kind in {"external_url", "internal_spread", "play_media"} and not (isinstance(action.get("label"), str) and action["label"].strip()):
                    raise ValueError("Action requires a label")
                if kind == "external_url" and not safe_url(action.get("url")):
                    raise ValueError("Unsafe action URL")
                if kind == "internal_spread" and action.get("target_spread_id") not in spread_ids:
                    raise ValueError("Unknown spread target")
                if kind == "play_media" and layers.get(action.get("target_layer_id")) not in {"video", "audio_widget"}:
                    raise ValueError("Unknown media target")
                bounds = layer.get("pct_bounds")
                if bounds is not None:
                    x, y, w, h = (bounds[k] for k in ("x", "y", "width", "height"))
                    if min(x, y) < 0 or min(w, h) <= 0 or x + w > 100 or y + h > 100:
                        raise ValueError("Invalid percentage bounds")
            except (ValueError, KeyError, TypeError, AttributeError, ET.ParseError) as exc:
                errors.append(f"Layer {layer.get('id', '?')}: {exc}")
    return errors


def book_jsonld(data):
    context = json.loads((Path(__file__).resolve().parents[1] / "schemas/dcterms-context.jsonld").read_text(encoding="utf-8"))
    result = {**context, "title": data["title"]}
    if data.get("language"):
        result["language"] = data["language"]
    meta = (data.get("book") or {}).get("description_metadata") or {}
    for key, term in (("creators", "creator"), ("description", "description"), ("identifier", "identifier"),
                      ("rights_statement", "rights"), ("license_url", "license")):
        if meta.get(key):
            result[term] = meta[key]
    return result
