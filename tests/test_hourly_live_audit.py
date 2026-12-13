import unittest,io,zipfile
from datetime import datetime,timezone,timedelta
from scripts.hourly_live_audit import parse_zip,compare,window_status
T=datetime(2026,12,13,12,tzinfo=timezone.utc)
def archive(lines):
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w") as z:z.writestr("produkt_test.txt",lines)
    return b.getvalue()
class LiveAuditTests(unittest.TestCase):
    def test_hourly(self):
        rows=parse_zip(archive("STATIONS_ID;MESS_DATUM;TT_TU;RF_TU\n03379;2026121311;5;80\n03379;2026121310;-999;75"),"03379",False,T)
        self.assertEqual(rows[T-timedelta(hours=1)],(5,80))
        self.assertEqual(rows[T-timedelta(hours=2)],(None,75))
    def test_ten(self):
        rows=parse_zip(archive("STATIONS_ID;MESS_DATUM;TT_10;RF_10\n03379;202612131150;5;80"),"03379",True,T)
        self.assertEqual(compare({T:(5,80)},rows)["-10"]["temperature_c"]["mae"],0)
    def test_invalid(self):
        for row in ("01262;2026121311;5;80","03379;2026121313;5;80","03379;2026121311;nan;80","03379;2026121311;5;101"):
            with self.assertRaises(ValueError):parse_zip(archive("STATIONS_ID;MESS_DATUM;TT_TU;RF_TU\n"+row),"03379",False,T)
    def test_window(self):
        rows={T-timedelta(hours=i):(5,80) for i in range(2,27)}
        self.assertTrue(window_status(rows,T,2)["complete"])
        self.assertFalse(window_status(rows,T,1)["complete"])
        self.assertFalse(window_status(rows,T,6)["complete"])
