import unittest
import io,zipfile
from datetime import datetime,timezone
from scripts.hourly_live import parse_latest,probe
from scripts.hourly_product import forecast
class ProductTests(unittest.TestCase):
    def test_gate(self):
        status,p=forecast()
        self.assertEqual(status,503)
        self.assertEqual(p["forecasts"],[])
    def test_demo(self):
        status,p=forecast("demo",datetime(2025,1,1,tzinfo=timezone.utc))
        self.assertEqual(status,200)
        self.assertEqual([r["horizon_hours"] for r in p["forecasts"]],list(range(1,13)))
        self.assertEqual(p["status"],"synthetic_demo")
    def test_stale(self):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as z:
            z.writestr("produkt_test.txt","STATIONS_ID;MESS_DATUM;TT_TU;RF_TU\n03379;2025010100;5;60\n03379;2025010101;-999;60\n")
        p=parse_latest(buf.getvalue(),"03379",datetime(2025,1,1,4,tzinfo=timezone.utc))
        self.assertEqual(p["age_hours"],4)
        self.assertEqual(p["freshness"],"stale")
        with self.assertRaises(ValueError): parse_latest(buf.getvalue(),"01262",datetime(2025,1,1,4,tzinfo=timezone.utc))
    def test_unavailable(self):
        def fail(url): raise TimeoutError()
        p=probe(fail)
        self.assertFalse(p["availability_verified"])
        self.assertTrue(all(s["freshness"]=="unavailable" for s in p["stations"]))
