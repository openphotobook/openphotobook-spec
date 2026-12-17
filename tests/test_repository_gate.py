import unittest

from tools.check_repository import inspect_manifest


class RepositoryGateTests(unittest.TestCase):
    def test_nested_private_data_and_local_paths_are_rejected(self):
        issues = inspect_manifest({"extensions": {"vendor": {"billing_address": "private"}},
                                   "assets": [{"asset_path": "C:\\Users\\example.jpg"}]})
        self.assertEqual(len(issues), 2)

    def test_portable_data_is_accepted(self):
        self.assertEqual(inspect_manifest({"assets": [{"asset_path": "assets/photos/example.jpg"}],
                                           "extensions": {"vendor": {"future": True}}}), [])
