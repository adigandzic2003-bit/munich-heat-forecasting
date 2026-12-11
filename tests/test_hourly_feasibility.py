import io
import unittest
import zipfile
from scripts.audit_hourly_feasibility import inspect, EXPECTED

class TestFeasibility(unittest.TestCase):
    def test_counts(self):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as z:
            z.writestr("produkt_test.txt","STATIONS_ID;MESS_DATUM;TT_TU;RF_TU\n3379;2009010100;2;80\n3379;2009010100;2;80\n3379;2009010101;-999;101\n1262;2009010102;4;50\n3379;2008123123;1;90\n")
        d,v=inspect(buf.getvalue(),"03379",["TT_TU","RF_TU"])
        self.assertEqual(EXPECTED,149016)
        self.assertEqual(d["duplicate_rows"],1)
        self.assertEqual(d["invalid_keys"]["station"],1)
        self.assertEqual(d["variables"]["TT_TU"]["sentinel"],1)
        self.assertEqual(d["variables"]["RF_TU"]["range_flag"],1)
        self.assertEqual(len(v["TT_TU"]),1)
