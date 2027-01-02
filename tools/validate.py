#!/usr/bin/env python3
"""Reference validator for OpenPhotobook manifest files (Apache-2.0)."""

from __future__ import annotations

import json
import hashlib
import re
import sys
from pathlib import Path
from typing import Any

SEMVER_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?$")
ALLOWED_UNITS = {"mm", "px", "pct"}
ALLOWED_PRODUCTS = {"photobook", "calendar", "booklet", "card_deck", "single_print"}
ALLOWED_BINDINGS = {"hardcover", "layflat", "softcover", "saddle_stitch", "spiral", "none"}
ALLOWED_LAYER_TYPES = {"image", "text", "shape", "audio", "video", "hotspot", "photo", "clipart", "qr_code", "audio_widget"}


def is_portable_relative_path(value: str) -> bool:
    if not value or value.startswith("/") or chr(92) in value:
        return False
    if re.match(r"^[A-Za-z]:", value):
        return False
    parts = value.split("/")
    return ".." not in parts


def canonical_package_digest(manifest: dict[str, Any], inventory: list[dict[str, Any]]) -> str:
    import rfc8785

    payload = dict(manifest)
    payload.pop("integrity", None)
    manifest_bytes = rfc8785.dumps(payload)
    normalized = sorted(inventory, key=lambda item: item["path"])
    inventory_bytes = rfc8785.dumps(normalized)
    return hashlib.sha256(b"opb-package-v1\n" + manifest_bytes + b"\n" + inventory_bytes).hexdigest()


def package_inventory(root: Path, manifest_file: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    seen: set[str] = set()
    for path in sorted(root.rglob("*")):
        if path.is_dir():
            continue
        if path.is_symlink():
            raise ValueError(f"Symlink in OPB package: {path.relative_to(root).as_posix()}")
        rel = path.relative_to(root).as_posix()
        if path.resolve() == manifest_file.resolve():
            continue
        if not is_portable_relative_path(rel):
            raise ValueError(f"Unsafe OPB package path: {rel}")
        if rel.casefold() in seen:
            raise ValueError(f"Duplicate OPB package path: {rel}")
        seen.add(rel.casefold())
        digest = hashlib.sha256()
        size = 0
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
                size += len(block)
        records.append({"path": rel, "size": size, "sha256": digest.hexdigest()})
    return records


def referenced_asset_paths(
    value: Any,
    *,
    _in_layer: bool = False,
    _in_extensions: bool = False,
) -> set[str]:
    keys = {
        "path", "asset_path", "preview_path", "thumb_path", "cutout_path", "poster_path",
        "preview_loop_path", "source_video_path", "filmstrip_path", "audio_path", "derived_audio_path",
        "cover_rel_path", "icc_profile_rel_path", "src", "strip_rel_path", "master_image_rel_path", "image_path",
        "mask_asset_url", "frame_asset_url",
    }
    found: set[str] = set()
    if isinstance(value, dict):
        for key, child in value.items():
            if key == "extensions" and isinstance(child, dict):
                found.update(referenced_asset_paths(child, _in_layer=False, _in_extensions=True))
            elif key == "layers" and not _in_extensions and isinstance(child, list):
                for layer_item in child:
                    found.update(referenced_asset_paths(layer_item, _in_layer=True, _in_extensions=False))
            elif key == "frame" and _in_layer and not _in_extensions and isinstance(child, dict):
                asset_url = child.get("asset_url")
                if isinstance(asset_url, str) and asset_url:
                    found.add(asset_url)
                found.update(referenced_asset_paths(child, _in_layer=False, _in_extensions=False))
            elif key == "derivatives" and isinstance(child, dict):
                found.update(path for path in child.values() if isinstance(path, str) and path)
            elif key in keys and isinstance(child, str) and child:
                found.add(child)
            else:
                found.update(referenced_asset_paths(child, _in_layer=False, _in_extensions=_in_extensions))
    elif isinstance(value, list):
        for child in value:
            found.update(referenced_asset_paths(child, _in_layer=_in_layer, _in_extensions=_in_extensions))
    return found


def validate_manifest(data: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["Manifest root must be a JSON object."]

    if __package__:
        from .portable_semantics import validate_portable
    else:
        from portable_semantics import validate_portable
    if data.get("spec_version") in ("0.5.0-draft", "0.5.1-draft", "0.6.0-draft", "0.6.2-draft", "0.6.3-draft") and isinstance(data.get("spreads"), list):
        errors.extend(validate_portable(data))
    if data.get("spec_version") not in {"0.5.0-draft", "0.5.1-draft", "0.6.0-draft", "0.6.2-draft", "0.6.3-draft"}:
        errors.append("Unsupported specification version.")
    if data.get("spec") != "openphotobook":
        errors.append("Field 'spec' must equal 'openphotobook'.")

    if data.get("spec_version") in {"0.5.0-draft", "0.5.1-draft", "0.6.0-draft", "0.6.2-draft", "0.6.3-draft"}:
        if not isinstance(data.get("title"), str) or not data["title"].strip():
            errors.append("Field 'title' must be a non-empty string.")
        if "book" in data and (not isinstance(data["book"], dict) or not isinstance(data["book"].get("id"), str)):
            errors.append("Field 'book.id' must be a string when book metadata is present.")
        fonts = data.get("fonts")
        if fonts is not None:
            if not isinstance(fonts, list):
                errors.append("Field 'fonts' must be an array.")
            else:
                for fidx, font in enumerate(fonts):
                    if not isinstance(font, dict):
                        errors.append(f"fonts[{fidx}] must be an object.")
                        continue
                    for pkey in ("path", "license_file"):
                        pval = font.get(pkey)
                        if not isinstance(pval, str) or not is_portable_relative_path(pval):
                            errors.append(f"fonts[{fidx}].{pkey} must be a portable relative POSIX path.")

    rights = data.get("rights")
    if rights is not None and not isinstance(rights, dict):
        errors.append("Field 'rights' must be an object.")
    integrity = data.get("integrity")
    if integrity is not None:
        if not isinstance(integrity, dict) or integrity.get("algorithm") != "sha-256" or integrity.get("scope") != "opb-package-v1":
            errors.append("Field 'integrity' must declare sha-256 with scope opb-package-v1.")
        elif not isinstance(integrity.get("digest"), str) or not re.fullmatch(r"[a-f0-9]{64}", integrity["digest"]):
            errors.append("Field 'integrity.digest' must be a lowercase SHA-256 digest.")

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

    spreads = data.get("spreads")
    if not isinstance(spreads, list) or not spreads:
        errors.append("Field 'spreads' must be a non-empty array.")
        return errors
    for idx, spread in enumerate(spreads):
        prefix = f"spreads[{idx}]"
        if not isinstance(spread, dict):
            errors.append(f"{prefix} must be an object.")
            continue
        if data.get("spec_version") in {"0.5.0-draft", "0.5.1-draft", "0.6.0-draft", "0.6.2-draft", "0.6.3-draft"}:
            editor_controls = {"auto_layout_enabled", "auto_layout_mode", "auto_layout_gap_mm", "auto_layout_margin_mm"}
            present = sorted(editor_controls & set(spread))
            if present:
                errors.append(f"{prefix} contains editor-only auto-layout controls: {', '.join(present)}.")
        for req in ("id", "name", "layers"):
            if req not in spread:
                errors.append(f"{prefix} missing required field '{req}'.")
        layers = spread.get("layers", [])
        if not isinstance(layers, list):
            errors.append(f"{prefix}.layers must be an array.")
            continue
        for l_idx, layer in enumerate(layers):
            l_prefix = f"{prefix}.layers[{l_idx}]"
            if not isinstance(layer, dict):
                errors.append(f"{l_prefix} must be an object.")
                continue
            for req in ("id", "type", "x_mm", "y_mm", "width_mm", "height_mm"):
                if req not in layer:
                    errors.append(f"{l_prefix} missing required field '{req}'.")
            if layer.get("type") not in ALLOWED_LAYER_TYPES:
                errors.append(f"{l_prefix}.type must be one of {sorted(ALLOWED_LAYER_TYPES)}.")
            for path_field in ("src", "poster_path", "preview_loop_path", "source_video_path", "audio_path", "model_3d_path", "asset_path", "mask_asset_url", "frame_asset_url"):
                if path_field in layer and layer[path_field] is not None:
                    val = layer[path_field]
                    if not isinstance(val, str) or not is_portable_relative_path(val):
                        errors.append(f"{l_prefix}.{path_field} must be a portable relative POSIX path.")

            for group, field in (("frame", "asset_url"), ("pattern_overlay", "asset_path")):
                values = layer.get(group)
                if isinstance(values, dict) and values.get(field) is not None:
                    val = values[field]
                    if not isinstance(val, str) or not is_portable_relative_path(val):
                        errors.append(f"{l_prefix}.{group}.{field} must be a portable relative POSIX path.")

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
        print('Error: jsonschema is required; install dependencies with pip install -r requirements.txt.', file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001
        print(f"JSON Schema validation failed: {exc}", file=sys.stderr)
        return 1

    errors = validate_manifest(payload)
    integrity = payload.get("integrity") if isinstance(payload, dict) else None
    if integrity is not None:
        try:
            inventory = package_inventory(target.parent, target)
            if integrity.get("file_count") != len(inventory) or integrity.get("digest") != canonical_package_digest(payload, inventory):
                errors.append("Package integrity digest does not match the manifest and package files.")
            included = {item["path"] for item in inventory}
            missing = sorted(referenced_asset_paths(payload) - included)
            if missing:
                errors.append(f"Referenced package files are missing: {', '.join(missing[:8])}")
        except Exception as exc:  # noqa: BLE001
            errors.append(f"Could not verify package integrity: {exc}")
    if errors:
        print(f"Validation failed for {target}:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"OK: {target} passed JSON Schema and portability checks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
