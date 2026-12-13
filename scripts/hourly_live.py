"""WP12: DWD recent archive freshness probe; no operational availability claim."""
import csv
import io
import re
import zipfile
import time
from urllib.error import URLError
from datetime import datetime, timezone
from urllib.request import urlopen

BASE="https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/air_temperature/recent/"
STATIONS=("03379","01262")

def fetch(url):
    for attempt in range(3):
        try:
            with urlopen(url,timeout=20) as response:
                data=response.read(12_000_001)
            break
        except (TimeoutError, URLError, OSError):
            if attempt==2: raise
            time.sleep(2**attempt)
    if len(data)>12_000_000: raise ValueError("archive too large")
    return data

def parse_latest(data,station,now):
    if now.tzinfo is None: raise ValueError("aware clock required")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names=[n for n in z.namelist() if n.rsplit("/",1)[-1].startswith("produkt_") and n.endswith(".txt")]
        if len(names)!=1 or z.getinfo(names[0]).file_size>30_000_000: raise ValueError("invalid product")
        rows=csv.DictReader(io.StringIO(z.read(names[0]).decode("latin1")),delimiter=";")
        latest=None; seen=set()
        for row in rows:
            row={k.strip():v.strip() for k,v in row.items()}
            if row["STATIONS_ID"].zfill(5)!=station: raise ValueError("station mismatch")
            t=datetime.strptime(row["MESS_DATUM"],"%Y%m%d%H").replace(tzinfo=timezone.utc)
            if t in seen or t>now: raise ValueError("invalid reference time")
            seen.add(t)
            temp,rh=float(row["TT_TU"]),float(row["RF_TU"])
            if temp==-999 or rh==-999: continue
            if not -40<=temp<=50 or not 0<=rh<=100: raise ValueError("invalid measurement")
            if latest is None or t>latest[0]: latest=(t,temp,rh)
    if latest is None: raise ValueError("no valid pair")
    t,temp,rh=latest
    age=(now-t).total_seconds()/3600
    return {"station":station,"reference_time_utc":t.isoformat(),"retrieved_at_utc":now.isoformat(),
            "age_hours":age,"freshness":"candidate_fresh" if age<=2 else "stale",
            "temperature_c":temp,"relative_humidity_pct":rh}

def probe(get=fetch,clock=lambda:datetime.now(timezone.utc)):
    result=[]
    for station in STATIONS:
        try:
            data=get(BASE+f"stundenwerte_TU_{station}_akt.zip")
            result.append(parse_latest(data,station,clock()))
        except Exception as exc:
            result.append({"station":station,"freshness":"unavailable","error":type(exc).__name__})
    return {"source":"DWD recent hourly archives","availability_verified":False,"stations":result}

if __name__=="__main__":
    import json
    print(json.dumps(probe(),indent=2))
