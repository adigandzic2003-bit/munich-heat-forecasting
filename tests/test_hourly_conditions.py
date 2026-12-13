import unittest
from datetime import datetime,timezone
from scripts.hourly_conditions import parse_poi,CODES
T=datetime(2026,12,13,12,30,tzinfo=timezone.utc)
def raw(data,station="10865"):
    return ("surface observations;Parameter description;present_weather\n"+station+";Unit;CODE_TABLE\nDatum;Uhrzeit (UTC);aktuelles Wetter\n"+data).encode()
class ConditionsTests(unittest.TestCase):
    def test_map(self):
        self.assertEqual(set(CODES),set(range(1,32)))
        self.assertEqual(parse_poi(raw("13.12.26;12:00;10"),"03379",T)["code"],"freezing-rain")
        self.assertEqual(parse_poi(raw("13.12.26;12:00;21"),"03379",T)["code"],"sleet")
    def test_latest_unknown_and_stale(self):
        self.assertIsNone(parse_poi(raw("13.12.26;11:00;1\n13.12.26;12:00;---"),"03379",T))
        self.assertIsNone(parse_poi(raw("13.12.26;10:00;1"),"03379",T))
    def test_wrong_station_future_duplicate(self):
        for data in (raw("13.12.26;12:00;1","10870"),raw("13.12.26;13:00;1"),raw("13.12.26;12:00;1\n13.12.26;12:00;2")):
            with self.assertRaises(ValueError):parse_poi(data,"03379",T)
