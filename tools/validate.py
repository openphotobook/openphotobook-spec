#!/usr/bin/env python3
"""Reference validator for OpenPhotobook manifest files (Apache-2.0)."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

SEMVER_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?$")
ALLOWED_UNITS = {"mm", "px", "pct"}
ALLOWED_PRODUCTS = {"photobook", "calendar", "booklet", "card_deck", "single_print"}
ALLOWED_BINDINGS = {"hardcover", "layflat", "softcover", "saddle_stitch", "spiral", "none"}
ALLOWED_LAYER_TYPES = {"image", "text", "shape", "audio", "video", "hotspot"}


def is_portable_relative_path(value: str) -> bool:
    if not value or value.startswith("/") or chr(92) in value:
        return False
    if re.match(r"^[A-Za-z]:", value):
        return False
    parts = value.split("/")
    return ".." not in parts


def validate_manifest(data: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["Manifest root must be a JSON object."]

    if data.get("spec") != "openphotobook":
        errors.append("Field 'spec' must equal 'openphotobook'.")

    spec_version = data.get("spec_version")
    if not isinstance(spec_version, str) or not SEMVER_RE.match(spec_version):
        errors.append("Field 'spec_version' must be a valid semantic version string.")

    min_compat = data.get("min_compatible_spec_version")
    if min_compat is not None and (not isinstance(min_compat, str) or not SEMVER_RE.match(min_compat)):
        errors.append("Field 'min_compatible_spec_version' must be a valid semantic version string.")

    prepress = data.get("prepress_profile")
    if prepress is not None:
        if not isinstance(prepress, dict):
            errors.append("Field 'prepress_profile' must be an object.")
        else:
            for req in ("id", "name", "vendor"):
                if not isinstance(prepress.get(req), str) or not prepress[req].strip():
                    errors.append(f"prepress_profile.{req} must be a non-empty string.")
            for ver_key in (
                "schema_version",
                "min_compatible_schema_version",
                "print_spec_version",
                "min_compatible_print_spec_version",
            ):
                if ver_key in prepress and (
                    not isinstance(prepress[ver_key], str) or not SEMVER_RE.match(prepress[ver_key])
                ):
                    errors.append(f"prepress_profile.{ver_key} must be a valid semantic version string.")
            icc_rel = prepress.get("icc_profile_rel_path")
            if icc_rel is not None and (not isinstance(icc_rel, str) or not is_portable_relative_path(icc_rel)):
                errors.append("prepress_profile.icc_profile_rel_path must be a portable relative POSIX path.")

    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        errors.append("Field 'title' must be a non-empty string.")

    unit = data.get("unit", "mm")
    if unit not in ALLOWED_UNITS:
        errors.append(f"Field 'unit' must be one of {sorted(ALLOWED_UNITS)}.")

    product_type = data.get("product_type", "photobook")
    if product_type not in ALLOWED_PRODUCTS:
        errors.append(f"Field 'product_type' must be one of {sorted(ALLOWED_PRODUCTS)}.")

    binding = data.get("binding")
    if binding is not None and binding not in ALLOWED_BINDINGS:
        errors.append(f"Field 'binding' must be one of {sorted(ALLOWED_BINDINGS)}.")

    pages = data.get("pages")
    if not isinstance(pages, list) or len(pages) == 0:
        errors.append("Field 'pages' must be a non-empty array.")
        return errors

    for idx, page in enumerate(pages):
        prefix = f"pages[{idx}]"
        if not isinstance(page, dict):
            errors.append(f"{prefix} must be an object.")
            continue
        for req in ("id", "index", "width", "height"):
            if req not in page:
                errors.append(f"{prefix} missing required field '{req}'.")
        bg = page.get("background")
        if isinstance(bg, dict) and "asset_path" in bg:
            if not isinstance(bg["asset_path"], str) or not is_portable_relative_path(bg["asset_path"]):
                errors.append(f"{prefix}.background.asset_path must be a portable relative POSIX path.")

        layers = page.get("layers", [])
        if not isinstance(layers, list):
            errors.append(f"{prefix}.layers must be an array.")
            continue

        for l_idx, layer in enumerate(layers):
            l_prefix = f"{prefix}.layers[{l_idx}]"
            if not isinstance(layer, dict):
                errors.append(f"{l_prefix} must be an object.")
                continue
            for req in ("id", "type", "x", "y", "width", "height"):
                if req not in layer:
                    errors.append(f"{l_prefix} missing required field '{req}'.")
            if layer.get("type") not in ALLOWED_LAYER_TYPES:
                errors.append(f"{l_prefix}.type must be one of {sorted(ALLOWED_LAYER_TYPES)}.")
            for path_field in ("asset_path", "poster_path"):
                if path_field in layer:
                    val = layer[path_field]
                    if not isinstance(val, str) or not is_portable_relative_path(val):
                        errors.append(f"{l_prefix}.{path_field} must be a portable relative POSIX path.")
            for nested_key in ("mask", "frame", "pattern_overlay"):
                nested = layer.get(nested_key)
                if isinstance(nested, dict) and "asset_path" in nested:
                    val = nested["asset_path"]
                    if not isinstance(val, str) or not is_portable_relative_path(val):
                        errors.append(f"{l_prefix}.{nested_key}.asset_path must be a portable relative POSIX path.")

    extensions = data.get("extensions")
    if extensions is not None:
        if not isinstance(extensions, dict) or any(not isinstance(v, dict) for v in extensions.values()):
            errors.append("Field 'extensions' must be an object mapping namespace keys to objects.")

    return errors


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: python tools/validate.py <path/to/manifest.json>", file=sys.stderr)
        return 2

    target = Path(argv[1])
    if not target.is_file():
        print(f"Error: File not found: {target}", file=sys.stderr)
        return 2

    try:
        payload = json.loads(target.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"Invalid JSON in {target}: {exc}", file=sys.stderr)
        return 1

    try:
        import jsonschema  # type: ignore

        schema_path = Path(__file__).resolve().parent.parent / "schemas" / "openphotobook.schema.json"
        if schema_path.is_file():
            schema_obj = json.loads(schema_path.read_text(encoding="utf-8"))
            jsonschema.validate(instance=payload, schema=schema_obj)
    except ImportError:
        pass
    except Exception as exc:  # noqa: BLE001
        print(f"JSON Schema validation failed: {exc}", file=sys.stderr)
        return 1

    errors = validate_manifest(payload)
    if errors:
        print(f"Validation failed for {target}:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"OK: {target} is valid according to OpenPhotobook v0.1.0-draft.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
