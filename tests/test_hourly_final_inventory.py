import unittest,tempfile
from pathlib import Path
from scripts.hourly_final_inventory import inspect

class InventoryTests(unittest.TestCase):
    def test_missing_approval_fails(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            with self.assertRaises(FileNotFoundError): inspect(root,root,root/"approval.json")
