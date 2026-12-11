import unittest
from datetime import datetime
from scripts.audit_hourly_quality import numeric, missing_runs, EXPECTED
class TestQuality(unittest.TestCase):
    def test_numeric(self):
        for x in ("-999","nan","inf","bad"):
            self.assertIsNone(numeric(x)[0])
        self.assertEqual(numeric("0"),(0.0,"numeric"))
    def test_missing_runs(self):
        self.assertEqual(len(EXPECTED),149016)
        excluded={datetime(2009,1,1,0),datetime(2009,1,1,1),datetime(2009,1,1,3)}
        self.assertEqual([x["hours"] for x in missing_runs(EXPECTED-excluded)],[2,1])
