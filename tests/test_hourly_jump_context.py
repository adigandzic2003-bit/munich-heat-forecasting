import unittest
import pandas as pd
from scripts.audit_hourly_jump_context import review

class ContextTests(unittest.TestCase):
    def fixture(self):
        rows=[]
        for station,temps in [("03379",[10,20,20,30]),("01262",[10,19,19,18])]:
            for i,(t,v) in enumerate(zip(pd.date_range("2020-01-01",periods=4,freq="h",tz="UTC"),temps)):
                d=v-temps[i-1] if i else float("nan")
                rows.append(dict(station_id=station,reference_time_utc=t,TT_TU=v,temperature_change_c=d,temperature_jump_flag=abs(d)>=8,QN_9=3))
        return pd.DataFrame(rows)
    def test_context(self):
        r=review(self.fixture())
        self.assertEqual(len(r),3)
        self.assertEqual((r.context=="concurrent_large_same_direction").sum(),2)
        self.assertEqual((r.context=="weak_or_opposing_peer_evidence").sum(),1)
        self.assertTrue(r.disposition.eq("retain_flagged_pending_review").all())
    def test_missing_flag_fails(self):
        f=self.fixture();f.loc[1,"temperature_jump_flag"]=False
        with self.assertRaises(ValueError): review(f)
