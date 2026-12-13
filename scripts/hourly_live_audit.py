"""WP23: candidate live source audit. Never authorizes operational inference."""
import csv, io, json, hashlib, zipfile, math
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.request import urlopen
try:
    from .hourly_live import BASE, STATIONS, fetch
except ImportError:
    from hourly_live import BASE, STATIONS, fetch

TEN="https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/air_temperature/"
POI="https://opendata.dwd.de/weather/weather_reports/poi/"
WMO={"03379":"10865","01262":"10870"}

def parse_zip(data,station,minute,now):
    if now.tzinfo is None: raise ValueError("aware clock required")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names=[n for n in z.namelist() if n.rsplit("/",1)[-1].startswith("produkt_") and n.endswith(".txt")]
        if len(names)!=1 or z.getinfo(names[0]).file_size>30_000_000: raise ValueError("invalid product")
        reader=csv.DictReader(io.StringIO(z.read(names[0]).decode("latin1")),delimiter=";")
        rows={}
        for raw in reader:
            row={k.strip():v.strip() for k,v in raw.items()}
            if row["STATIONS_ID"].zfill(5)!=station: raise ValueError("station mismatch")
            t=datetime.strptime(row["MESS_DATUM"],"%Y%m%d%H%M" if minute else "%Y%m%d%H").replace(tzinfo=timezone.utc)
            if t>now or t in rows or (minute and t.minute%10): raise ValueError("invalid timestamp")
            values=[]
            for key,lo,hi in (("TT_10" if minute else "TT_TU",-40,50),("RF_10" if minute else "RF_TU",0,100)):
                v=float(row[key])
                if v==-999: values.append(None)
                elif not math.isfinite(v) or not lo<=v<=hi: raise ValueError("invalid measurement")
                else: values.append(v)
            rows[t]=tuple(values)
    if not rows: raise ValueError("empty source")
    return rows

def compare(hourly,ten):
    # Compare exact minute and preceding ten minutes separately. Never silently
    # substitute candidate observations for training-compatible hourly values.
    result={}
    for offset in (0,-10):
        pairs=[(v,ten[t+timedelta(minutes=offset)]) for t,v in hourly.items() if t+timedelta(minutes=offset) in ten]
        stats={}
        for i,k in enumerate(("temperature_c","humidity_pct")):
            errors=[abs(a[i]-b[i]) for a,b in pairs if a[i] is not None and b[i] is not None]
            stats[k]={"n":len(errors),"mae":sum(errors)/len(errors) if errors else None,"max_abs":max(errors) if errors else None}
        result[str(offset)]=stats
    return result

def window_status(rows,issue,delay):
    # Largest feature lookback is 24h plus the scenario delay.
    cutoff=issue-timedelta(hours=delay)
    expected=[cutoff-timedelta(hours=i) for i in range(25)]
    missing=[t.isoformat() for t in expected if t not in rows or None in rows[t]]
    return {"delay_hours":delay,"cutoff_utc":cutoff.isoformat(),"required_hours":25,"missing_hours":missing,"complete":not missing}

def run(out,get=fetch,clock=lambda:datetime.now(timezone.utc)):
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    report={"status":"CANDIDATE_SOURCE_AUDIT_NOT_OPERATIONAL","availability_verified":False,"stations":{}}
    for station in STATIONS:
        evidence={}; parsed={}
        urls={"hourly":BASE+f"stundenwerte_TU_{station}_akt.zip","ten_recent":TEN+f"recent/10minutenwerte_TU_{station}_akt.zip","ten_now":TEN+f"now/10minutenwerte_TU_{station}_now.zip","poi":POI+WMO[station]+"-BEOB.csv"}
        for name,url in urls.items():
            try:
                raw=get(url);now=clock()
                (out/f"{station}_{name}.raw").write_bytes(raw)
                e={"url":url,"retrieved_at_utc":now.isoformat(),"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw)}
                if name!="poi":
                    rows=parse_zip(raw,station,name!="hourly",now);parsed[name]=rows
                    valid=[t for t,v in rows.items() if None not in v]
                    e.update(rows=len(rows),latest_valid_utc=max(valid).isoformat() if valid else None,age_hours=(now-max(valid)).total_seconds()/3600 if valid else None)
                else:
                    e["schema_preview"]=raw.decode("latin1").splitlines()[:3]
                    e["status"]="raw_candidate_only_not_mapped"
                evidence[name]=e
            except Exception as exc:
                evidence[name]={"url":url,"error":type(exc).__name__,"detail":str(exc)[:200]}
        if "hourly" in parsed and "ten_recent" in parsed:
            evidence["overlap"]=compare(parsed["hourly"],parsed["ten_recent"])
        issue=clock().replace(minute=0,second=0,microsecond=0)
        evidence["hourly_windows"]=[window_status(parsed.get("hourly",{}),issue,d) for d in (1,2,6)]
        report["stations"][station]=evidence
    (out/"report.json").write_text(json.dumps(report,indent=2,allow_nan=False))
    print(json.dumps(report,indent=2,allow_nan=False))
    return report

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--out",required=True);a=p.parse_args();run(a.out)
