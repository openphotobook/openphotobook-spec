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
        data['spec_version'] = '0.4.0-draft'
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
    def test_package_integrity_detects_modified_content(self):
        data = json.loads(EXAMPLE.read_text(encoding='utf-8'))
        data['spec_version'] = '0.4.0-draft'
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
if __name__ == '__main__': unittest.main()
