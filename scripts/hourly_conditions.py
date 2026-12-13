"""DWD POI observations, distinct from ML forecasts."""
import csv, io, re, json, hashlib
from datetime import datetime, timezone
from pathlib import Path
from scripts.hourly_live_audit import POI, WMO
from scripts.hourly_live import fetch

GROUPS={"clear":[1],"partly-cloudy":[2],"cloudy":[3,4],"fog":[5,6],"rain":[7,8,9,18,19],"freezing-rain":[10,11],"sleet":[12,13,20,21],"snow":[14,15,16,17,22,23,24,25],"thunderstorm":[26,27,28,29,30],"windy":[31]}
CODES={n:k for k,ns in GROUPS.items() for n in ns}

def parse_poi(raw,station,now):
    if now.tzinfo is None or station not in WMO: raise ValueError("invalid station or clock")
    rows=list(csv.reader(io.StringIO(raw.decode("utf-8-sig",errors="strict")),delimiter=";"))
    if len(rows)<4 or rows[0][:2]!=["surface observations","Parameter description"] or rows[1][0]!=WMO[station] or rows[2][:2]!=["Datum","Uhrzeit (UTC)"]: raise ValueError("unexpected POI header")
    col=rows[0].index("present_weather")
    if rows[1][col]!="CODE_TABLE": raise ValueError("unexpected code unit")
    parsed={}
    for row in rows[3:]:
        if not row or not any(row): continue
        if len(row)!=len(rows[0]): raise ValueError("unexpected row width")
        t=None
        for pattern in ("%d.%m.%y %H:%M","%d.%m.%Y %H:%M"):
            try: t=datetime.strptime(row[0]+" "+row[1],pattern).replace(tzinfo=timezone.utc);break
            except ValueError: pass
        if t is None or t>now or t in parsed: raise ValueError("invalid observation time")
        val=row[col].strip().replace(",",".")
        code=int(float(val)) if re.fullmatch(r"[0-9]+(?:\.0+)?",val) else None
        parsed[t]=code
    if not parsed: return None
    t=max(parsed);code=parsed[t]
    if (now-t).total_seconds()>7200 or code not in CODES: return None
    return {"source":"DWD","kind":"observation","station_id":station,"code":CODES[code],"dwd_present_weather_code":code,"observed_at_utc":t.isoformat(),"retrieved_at_utc":now.isoformat()}

def main():
    out=Path("poi-evidence");out.mkdir(exist_ok=False)
    raw=fetch(POI+WMO["03379"]+"-BEOB.csv")
    (out/"source.csv").write_bytes(raw)
    now=datetime.now(timezone.utc)
    result=parse_poi(raw,"03379",now)
    evidence={"status":"observation_diagnostic_only","sha256":hashlib.sha256(raw).hexdigest(),"current_conditions":result}
    (out/"report.json").write_text(json.dumps(evidence,indent=2,allow_nan=False))
    print(json.dumps(evidence,indent=2))
if __name__=="__main__":main()
