import copy, hashlib, json, subprocess, sys, tempfile, unittest
import rfc8785
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'tools' / 'validate.py'
EXAMPLE = ROOT / 'examples' / 'minimal-book' / 'manifest.json'
class ValidatorTests(unittest.TestCase):
    def test_missing_jsonschema_fails_closed(self):
        proc = subprocess.run([sys.executable, '-S', str(TOOL), str(EXAMPLE)], capture_output=True, text=True)
        self.assertNotEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('jsonschema', proc.stderr.lower())
    def test_rejects_bad_schema(self):
        data = json.loads(EXAMPLE.read_text(encoding='utf-8'))
        data['spreads'][0]['name'] = 7
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'invalid.json'
            path.write_text(json.dumps(data), encoding='utf-8')
            proc = subprocess.run([sys.executable, str(TOOL), str(path)], capture_output=True, text=True)
        self.assertNotEqual(proc.returncode, 0, proc.stdout)
    def test_accepts_both_examples(self):
        for path in sorted((ROOT / 'examples').glob('*/manifest.json')):
            with self.subTest(path=path):
                proc = subprocess.run([sys.executable, str(TOOL), str(path)], capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr)
    def test_core_rights_and_integrity_are_schema_fields(self):
        import jsonschema
        schema = json.loads((ROOT / 'schemas' / 'openphotobook.schema.json').read_text(encoding='utf-8'))
        data = json.loads(EXAMPLE.read_text(encoding='utf-8'))
        data['spec_version'] = '0.5.0-draft'
        data['min_compatible_spec_version'] = '0.5.0-draft'
        data['rights'] = {
            'visibility': 'unlisted',
            'access_code_required': True,
            'role_model': 'opb-book-v1',
            'permissions': {'comments': True, 'likes': True, 'guest_uploads': False, 'editable_copy': False},
        }
        data['integrity'] = {
            'algorithm': 'sha-256',
            'scope': 'opb-package-v1',
            'digest': 'a' * 64,
        }
        jsonschema.validate(instance=data, schema=schema)

    def test_v050_portable_style_and_printed_spine_are_core(self):
        import jsonschema

        schema = json.loads((ROOT / 'schemas' / 'openphotobook.schema.json').read_text(encoding='utf-8'))
        data = json.loads(EXAMPLE.read_text(encoding='utf-8'))
        data['spec_version'] = '0.5.0-draft'
        data['min_compatible_spec_version'] = '0.5.0-draft'
        data['book'] = {
            'id': 'portable-book-01',
            'design_style': {
                'name': 'Quiet paper',
                'heading_font': 'Georgia',
                'body_font': 'Segoe UI',
                'text_color': '#1e293b',
                'accent_color': '#4f46e5',
                'page_bg_color': '#ffffff',
                'photo_border_width_mm': 0,
                'photo_border_color': '#ffffff',
                'photo_corner_radius_mm': 0,
                'photo_shadow_enabled': False,
            },
            'spine_panorama': {
                'image_path': 'assets/spine-panorama.jpg',
                'image_width_px': 2400,
                'image_height_px': 1800,
                'book_height_mm': 210,
                'scale_mm_per_px': 0.1167,
                'y_offset_mm': 0,
                'x_start_mm': 0,
                'spine_width_mm': 15,
                'bleed_mm': 3,
                'height_alignment': 'bottom',
            },
        }
        data['extensions'] = {'thirdparty': {'future': {'opaque': [1, 'kept']}}}
        jsonschema.validate(instance=data, schema=schema)
        asset_id = data['assets'][0]['id']
        data['spreads'][0]['layers'][0]['asset_id'] = asset_id
        self.assertEqual(data['assets'][0]['id'], data['spreads'][0]['layers'][0]['asset_id'])

        invalid_path = copy.deepcopy(data)
        invalid_path['book']['spine_panorama']['image_path'] = '../private/panorama.jpg'
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=invalid_path, schema=schema)

    def test_v050_styled_fixture_json_round_trip_preserves_portable_fields(self):
        import json
        from copy import deepcopy
        from tools.validate import validate_manifest

        path = ROOT / 'examples' / 'prepress-styled-book' / 'manifest.json'
        manifest = json.loads(path.read_text(encoding='utf-8'))
        before = deepcopy(manifest)
        self.assertEqual(validate_manifest(manifest), [])

        restored = json.loads(json.dumps(manifest, ensure_ascii=False))
        self.assertEqual(restored, before)
        self.assertEqual(restored['book']['design_style']['name'], 'Quiet travel')
        self.assertEqual(restored['book']['spine_panorama']['image_path'], 'assets/spine-panorama.jpg')
        self.assertEqual(restored['spreads'][0]['edge_fade_mode'], 'warm_cream')
        self.assertTrue(restored['spreads'][0]['deckle_edge_enabled'])
        self.assertEqual(restored['assets'][0]['tags'], ['trip', 'summer'])
        self.assertEqual(restored['extensions']['thirdparty'], {'future': {'opaque': [1, 'kept']}})
        self.assertEqual(validate_manifest(restored), [])

    def test_v050_portable_appearance_defaults_are_stable(self):
        import json

        schema = json.loads((ROOT / 'schemas' / 'openphotobook.schema.json').read_text(encoding='utf-8'))
        spread = schema['$defs']['spread']['properties']
        style = schema['$defs']['designStyle']['properties']
        assert spread['edge_fade_mode']['default'] == 'none'
        assert spread['deckle_edge_enabled']['default'] is False
        assert style['name']['default'] == 'Eigener Buch-Stil'
        assert 'auto_layout_enabled' not in spread
        assert 'design_style' in schema['properties']['book']['properties']
        assert 'spine_panorama' in schema['properties']['book']['properties']

    def test_v050_spread_does_not_standardize_generation_controls(self):
        import jsonschema

        schema = json.loads((ROOT / 'schemas' / 'openphotobook.schema.json').read_text(encoding='utf-8'))
        data = json.loads(EXAMPLE.read_text(encoding='utf-8'))
        data['spec_version'] = '0.5.0-draft'
        data['spreads'][0]['auto_layout_enabled'] = True
        data['spreads'][0]['auto_layout_mode'] = 'masonry'
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=data, schema=schema)
    def test_package_integrity_detects_modified_content(self):
        data = json.loads(EXAMPLE.read_text(encoding='utf-8'))
        data['spec_version'] = '0.5.0-draft'
        data['min_compatible_spec_version'] = '0.5.0-draft'
        asset = b'portable sample content'
        example_image = b'example photo bytes'
        inventory = [
            {'path': 'assets/sample.bin', 'size': len(asset), 'sha256': hashlib.sha256(asset).hexdigest()},
            {'path': 'assets/photos/sample-landscape.jpg', 'size': len(example_image), 'sha256': hashlib.sha256(example_image).hexdigest()},
        ]
        inventory.sort(key=lambda item: item['path'])
        manifest_bytes = rfc8785.dumps(data)
        inventory_bytes = rfc8785.dumps(inventory)
        digest = hashlib.sha256(b'opb-package-v1\n' + manifest_bytes + b'\n' + inventory_bytes).hexdigest()
        data['integrity'] = {'algorithm': 'sha-256', 'scope': 'opb-package-v1', 'digest': digest, 'file_count': 2}
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'assets').mkdir()
            (root / 'assets' / 'sample.bin').write_bytes(asset)
            (root / 'assets' / 'photos').mkdir()
            (root / 'assets' / 'photos' / 'sample-landscape.jpg').write_bytes(example_image)
            manifest = root / 'manifest.json'
            manifest.write_text(json.dumps(data), encoding='utf-8')
            valid = subprocess.run([sys.executable, str(TOOL), str(manifest)], capture_output=True, text=True)
            self.assertEqual(valid.returncode, 0, valid.stderr)
            (root / 'assets' / 'sample.bin').write_bytes(b'modified')
            invalid = subprocess.run([sys.executable, str(TOOL), str(manifest)], capture_output=True, text=True)
            self.assertNotEqual(invalid.returncode, 0, invalid.stdout)
            self.assertIn('integrity', invalid.stderr.lower())
            missing = copy.deepcopy(data)
            missing.pop('integrity')
            missing['assets'] = [{'id': 'missing', 'filename': 'missing.jpg', 'path': 'assets/missing.jpg'}]
            empty_manifest_bytes = rfc8785.dumps(missing)
            empty_inventory_bytes = rfc8785.dumps([])
            missing['integrity'] = {
                'algorithm': 'sha-256', 'scope': 'opb-package-v1',
                'digest': hashlib.sha256(b'opb-package-v1\n' + empty_manifest_bytes + b'\n' + empty_inventory_bytes).hexdigest(),
                'file_count': 0,
            }
            manifest.write_text(json.dumps(missing), encoding='utf-8')
            missing_result = subprocess.run([sys.executable, str(TOOL), str(manifest)], capture_output=True, text=True)
            self.assertNotEqual(missing_result.returncode, 0, missing_result.stdout)
            self.assertIn('missing.jpg', missing_result.stderr)


class NullablePathTests(unittest.TestCase):
    def test_optional_layer_paths_follow_nullable_schema(self):
        from tools.validate import validate_manifest

        data = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        layer = data["spreads"][0]["layers"][0]
        for field in ("src", "poster_path", "mask_asset_url", "frame_asset_url"):
            layer[field] = None
        self.assertEqual(validate_manifest(data), [])
        layer["src"] = "../private.jpg"
        self.assertTrue(any("src" in issue for issue in validate_manifest(data)))
        layer.pop("src")
        for group, field in (("frame", "asset_url"), ("pattern_overlay", "asset_path")):
            layer[group] = {field: "../private.svg"}
            self.assertTrue(any(f"{group}.{field}" in issue for issue in validate_manifest(data)))
            layer.pop(group)


class NestedAssetReferenceTests(unittest.TestCase):
    def test_frame_asset_url_is_included_in_package_inventory(self):
        from tools.validate import referenced_asset_paths

        manifest = {"spreads": [{"layers": [{"frame": {"asset_url": "assets/frame.png"}}]}]}
        self.assertIn("assets/frame.png", referenced_asset_paths(manifest))

    def test_extension_frame_asset_url_is_not_treated_as_package_file(self):
        from tools.validate import referenced_asset_paths

        manifest = {
            "spreads": [{"layers": [{"frame": {"asset_url": "assets/frame.png"}}]}],
            "extensions": {
                "thirdparty": {
                    "frame": {"asset_url": "https://example.org/decoration"},
                }
            },
        }
        paths = referenced_asset_paths(manifest)
        self.assertIn("assets/frame.png", paths)
        self.assertNotIn("https://example.org/decoration", paths)


if __name__ == '__main__':
    unittest.main()
