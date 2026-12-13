"""WP04: verify core DWD metadata against immutable ZIPs, not live availability."""
import csv
import hashlib
import io
import json
import sys
import zipfile
from datetime import date, timedelta
from pathlib import Path

START = date(2009, 1, 1)
END = date(2025, 12, 31)
STATIONS = {"03379", "01262"}
FIELDS = {"TT_TU": "°C", "RF_TU": "%"}

def parse_date(value):
    return date.fromisoformat(f"{value[:4]}-{value[4:6]}-{value[6:8]}")

def rows(raw):
    reader = csv.DictReader(io.StringIO(raw.decode("latin1")), delimiter=";")
    return [dict((k.strip(), (v or "").strip()) for k, v in r.items() if k is not None)
            for r in reader if (next(iter(r.values())) or "").strip().isdigit()]

def coverage(records, start_key, end_key, start=START, end=END):
    """Check continuous inclusive calendar-day coverage; allow device overlaps."""
    intervals = sorted((parse_date(r[start_key]),
                        parse_date(r[end_key]) if r[end_key] else date.max)
                       for r in records)
    if any(a > b for a,b in intervals):
        raise ValueError("reversed metadata interval")
    cursor = start
    for a,b in intervals:
        if b < cursor:
            continue
        if a > cursor:
            raise ValueError("metadata coverage gap")
        if b >= end:
            return
        cursor = b + timedelta(days=1)
    raise ValueError("metadata coverage incomplete")

def overlapping(records, start_key, end_key):
    return [r for r in records if parse_date(r[start_key]) <= END
            and (not r[end_key] or parse_date(r[end_key]) >= START)]

def audit_archive(path, entry):
    station = entry["station"]
    data = path.read_bytes()
    if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
        raise ValueError("archive mismatch")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        def read(name):
            raw = z.read(name)
            result = rows(raw)
            if not result or any(next(iter(r.values())).zfill(5) != station for r in result):
                raise ValueError("metadata station mismatch: " + name)
            return result
        parameter = read(f"Metadaten_Parameter_tu_stunde_{station}.txt")
        geo = overlapping(read(f"Metadaten_Geographie_{station}.txt"), "von_datum", "bis_datum")
        coverage(geo, "von_datum", "bis_datum")
        evidence = {}
        for field, unit in FIELDS.items():
            p = overlapping([r for r in parameter if r["Parameter"] == field], "Von_Datum", "Bis_Datum")
            coverage(p, "Von_Datum", "Bis_Datum")
            if any(r["Einheit"] != unit or r["Zusatz-Info"] != "Stundenwerte in UTC"
                   or "SYNOP-Meldungen" not in r["Datenquelle (Strukturversion=SV)"] for r in p):
                raise ValueError("unapproved time reference or unit")
            device_name = "Lufttemperatur" if field == "TT_TU" else "Rel_Feuchte"
            devices = overlapping(read(f"Metadaten_Geraete_{device_name}_{station}.txt"), "Von_Datum", "Bis_Datum")
            coverage(devices, "Von_Datum", "Bis_Datum")
            if any(float(r["Geberhoehe ueber Grund [m]"]) != 2 for r in devices):
                raise ValueError("unexpected sensor height")
            evidence[field] = {"parameter": p, "devices": devices}
        return {"station": station, "archive_sha256": entry["sha256"], "geography": geo, "fields": evidence}

def main(root, manifest_path, out):
    manifest = json.loads(manifest_path.read_text())
    if json.loads((root / "manifest.json").read_text()) != manifest:
        raise ValueError("manifest mismatch")
    entries = [e for e in manifest["archives"] if e["group"] == "air_temperature"]
    if len(entries) != 2 or {e["station"] for e in entries} != STATIONS:
        raise ValueError("expected exactly two core archives")
    evidence = [audit_archive(root / "raw" / "air_temperature" / e["url"].rsplit("/", 1)[-1], e) for e in entries]
    result = {"status": "core_reference_metadata_verified_not_live_availability",
              "start": START.isoformat(), "end": END.isoformat(), "stations": evidence}
    out.mkdir(parents=True, exist_ok=True)
    (out / "core_metadata_evidence.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print("CORE_METADATA_VERIFIED", json.dumps(result, ensure_ascii=False), flush=True)

if __name__ == "__main__":
    main(*(Path(x) for x in sys.argv[1:]))
