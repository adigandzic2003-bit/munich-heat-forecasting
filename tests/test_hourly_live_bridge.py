import unittest
from datetime import datetime,timezone,timedelta
from scripts.hourly_live_bridge import bridge
from scripts.hourly_live_audit import window_status
T=datetime(2026,12,13,12,tzinfo=timezone.utc)
class BridgeTests(unittest.TestCase):
    def test_complete_cutoff_and_preference(self):
        ref={T-timedelta(hours=i):(4,80) for i in range(12,27)}
        now={T-timedelta(hours=i,minutes=10):(5,81) for i in range(0,13)}
        rows,labels,conflicts=bridge(ref,{},now,T,2)
        self.assertTrue(window_status(rows,T,2)["complete"])
        self.assertEqual(len(rows),25)
        self.assertEqual(rows[T-timedelta(hours=12)],(4,80))
        self.assertEqual(labels[T-timedelta(hours=2)],"ten_now_minus10")
        self.assertFalse(conflicts)
        self.assertNotIn(T,rows)
    def test_conflict_and_missing_not_filled(self):
        k=T-timedelta(hours=2,minutes=10)
        rows,labels,conflicts=bridge({}, {k:(5,80)}, {k:(6,80)},T,2)
        self.assertEqual(rows,{})
        self.assertEqual(len(conflicts),1)
    def test_no_rounding_or_future_substitution(self):
        rows,_,_=bridge({}, {}, {T-timedelta(hours=2):(5,80)},T,2)
        self.assertEqual(rows,{})
