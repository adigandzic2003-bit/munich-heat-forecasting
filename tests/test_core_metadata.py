import hashlib
import tempfile
import unittest
import zipfile
from datetime import date
from pathlib import Path
from scripts.audit_core_metadata import audit_archive, coverage, rows

class MetadataTests(unittest.TestCase):
    def test_inclusive_coverage_and_overlap(self):
        coverage([{"s":"20090101","e":"20100101"},{"s":"20091201","e":""}],"s","e")
        with self.assertRaises(ValueError):
            coverage([{"s":"20090101","e":"20100101"},{"s":"20100103","e":""}],"s","e")
        with self.assertRaises(ValueError):
            coverage([{"s":"20100101","e":"20090101"}],"s","e")
    def test_parse_footer_and_blank_end(self):
        self.assertEqual(rows(b"Stations_id;von_datum;bis_datum\n 3379;20000101;   \ngeneriert: metadata\n"),
                         [{"Stations_id":"3379","von_datum":"20000101","bis_datum":""}])
    def test_archive_contract(self):
        def build(zone="Stundenwerte in UTC",height="2",unit="°C",station="3379"):
            with tempfile.TemporaryDirectory() as tmp:
                p=Path(tmp)/"source.zip"
                with zipfile.ZipFile(p,"w") as z:
                    def put(name,s): z.writestr(name,s.encode("latin1"))
                    put("Metadaten_Parameter_tu_stunde_03379.txt",
                        "Stations_ID;Von_Datum;Bis_Datum;Parameter;Einheit;Zusatz-Info;Datenquelle (Strukturversion=SV)\n"
                        +f"{station};20010101;20260418;TT_TU;{unit};{zone};SYNOP-Meldungen\n"
                        +f"{station};20010101;20260418;RF_TU;%;{zone};SYNOP-Meldungen\n")
                    put("Metadaten_Geographie_03379.txt",f"Stations_id;von_datum;bis_datum\n{station};19970101;\n")
                    for field in ("Lufttemperatur","Rel_Feuchte"):
                        put(f"Metadaten_Geraete_{field}_03379.txt",
                            f"Stations_ID;Von_Datum;Bis_Datum;Geberhoehe ueber Grund [m]\n{station};19970101;20260419;{height}\n")
                data=p.read_bytes()
                entry={"station":"03379","bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}
                return audit_archive(p,entry)
        self.assertEqual(set(build()["fields"]),{"TT_TU","RF_TU"})
        for kwargs in ({"zone":"Stundenwerte in MEZ"},{"height":"5"},{"unit":"K"},{"station":"1262"}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                build(**kwargs)
