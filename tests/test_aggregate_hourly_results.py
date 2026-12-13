import tempfile,unittest
from scripts.aggregate_hourly_results import collect,EXPECTED
class AggregateTests(unittest.TestCase):
    def test_matrix(self):
        self.assertEqual(len(EXPECTED),72)
    def test_missing_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError,"incomplete matrix"): collect(d,"hash")
