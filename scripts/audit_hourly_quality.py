"""Independent offline audit of immutable hourly archives. No cleaning or fitting."""
import csv, hashlib, io, json, math, sys, zipfile
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

START=datetime(2009,1,1); END=datetime(2026,1,1)
H=timedelta(hours=1)
EXPECTED={START+i*H for i in range((END-START)//H)}
FIELDS={"air_temperature":["TT_TU","RF_TU"],"pressure":["P","P0"],"wind":["F","D"],"sun":["SD_SO"],"precipitation":["R1","RS_IND","WRTR"],"cloudiness":["V_N","V_N_I"],"weather_phenomena":["WW"]}
# Screening bounds only, not automatic exclusion. Verify units and special codes in metadata.
BOUNDS={"TT_TU":(-50,55),"RF_TU":(0,100),"P":(800,1100),"P0":(850,1100),"F":(0,100),"D":(0,360),"SD_SO":(0,60),"R1":(0,300)}
CATEGORICAL={"D","RS_IND","WRTR","V_N","V_N_I","WW"}
def missing_runs(valid):
    missing=sorted(EXPECTED-set(valid))
    runs=[]
    for t in missing:
        if runs and t==runs[-1][1]+H: runs[-1][1]=t
        else: runs.append([t,t])
    return [{"start":a.isoformat(),"end":b.isoformat(),"hours":(b-a)//H+1} for a,b in sorted(runs,key=lambda p:p[1]-p[0],reverse=True)[:10]]
def numeric(s):
    try:
        v=float(s)
        if v==-999: return None,"sentinel"
        if not math.isfinite(v): return None,"nonfinite"
        return v,"numeric"
    except (ValueError,TypeError): return None,"parse_error"
def inspect(path,e,out):
    data=path.read_bytes()
    if len(data)!=e["bytes"] or hashlib.sha256(data).hexdigest()!=e["sha256"]: raise ValueError("archive mismatch "+str(path))
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if z.testzip(): raise ValueError("CRC failure")
        prod=[n for n in z.namelist() if Path(n).name.startswith("produkt_") and n.endswith(".txt")]
        if len(prod)!=1: raise ValueError("product count")
        # Preserve readable original metadata separately, without interpreting dates automatically.
        meta=out/"metadata"/e["station"]/e["group"]; meta.mkdir(parents=True,exist_ok=True)
        for n in z.namelist():
            if Path(n).name.startswith("Metadaten_") and n.endswith(".txt"):
                (meta/Path(n).name).write_bytes(z.read(n))
        reader=csv.reader(io.StringIO(z.read(prod[0]).decode("latin1")),delimiter=";")
        columns=[v.strip() for v in next(reader)]
        if len(columns)!=len(set(columns)): raise ValueError("duplicate headers")
        fields=FIELDS[e["group"]]
        absent=set(fields)-set(columns)
        if absent: raise ValueError("missing columns "+str(absent))
        values={v:{} for v in fields}; counts={v:Counter() for v in fields}
        codes={v:Counter() for v in fields if v in CATEGORICAL}
        qn=Counter(); keys=Counter(); raw_errors=Counter(); missing_hour=Counter()
        for row in reader:
            if len(row)!=len(columns): raw_errors["row_width"]+=1; continue
            d=dict(zip(columns,row))
            if d["STATIONS_ID"].strip().zfill(5)!=e["station"]: raw_errors["wrong_station"]+=1; continue
            try: t=datetime.strptime(d["MESS_DATUM"].strip(),"%Y%m%d%H")
            except ValueError: raw_errors["timestamp"]+=1; continue
            if t not in EXPECTED: continue
            keys[t]+=1
            for k in columns:
                if k.startswith("QN_"): qn[k+":"+d[k].strip()]+=1
            for v in fields:
                x,status=numeric(d[v].strip()); counts[v][status]+=1
                if x is None: continue
                if v in codes: codes[v][str(x)]+=1
                if v in BOUNDS and not BOUNDS[v][0]<=x<=BOUNDS[v][1]: counts[v]["screening_flag"]+=1
                values[v][t]=x
        for t in EXPECTED-set(keys): missing_hour[str(t.hour)]+=1
        duplicates=sum(n-1 for n in keys.values())
        stats={}
        for v,vs in values.items():
            ordered=sorted(vs.items())
            jumps=[]
            if v in ("TT_TU","P","P0"):
                jumps=sorted(((abs(b[1]-a[1]),b[0].isoformat()) for a,b in zip(ordered,ordered[1:]) if b[0]-a[0]==H),reverse=True)[:10]
            stats[v]={"counts":dict(counts[v]),"valid_unique":len(vs),"min":min(vs.values(),default=None),"max":max(vs.values(),default=None),"missing_runs":missing_runs(vs),"largest_hourly_changes":jumps,"codes":dict(codes.get(v,{}))}
        return {"station":e["station"],"group":e["group"],"unique_rows":len(keys),"duplicates":duplicates,"raw_errors":dict(raw_errors),"quality_codes":dict(qn),"absent_by_utc_hour":dict(missing_hour),"variables":stats},values
def main(root,out,manifest_path):
    out.mkdir(parents=True,exist_ok=True)
    manifest=json.loads(manifest_path.read_text())
    if json.loads((root/"manifest.json").read_text())!=manifest: raise ValueError("manifest mismatch")
    rows=[]; all_values={}
    for e in manifest["archives"]:
        p=root/"raw"/e["group"]/e["url"].rsplit("/",1)[1]
        detail,values=inspect(p,e,out); rows.append(detail)
        all_values.update({(e["station"],v):x for v,x in values.items()})
        print("AUDIT",json.dumps(detail,ensure_ascii=False),flush=True)
    core=[all_values[(s,v)] for s in ("03379","01262") for v in ("TT_TU","RF_TU")]
    common=set.intersection(*(set(v) for v in core))
    cross={}
    for v in ("TT_TU","RF_TU","P0"):
        a,b=(all_values[(s,v)] for s in ("03379","01262"))
        pairs=sorted((abs(a[t]-b[t]),t.isoformat()) for t in a.keys()&b.keys())
        cross[v]={"paired_hours":len(pairs),"median_abs_difference":median(x[0] for x in pairs),"largest_differences":pairs[-10:][::-1]}
    summary={"expected_hours":len(EXPECTED),"common_core_numeric_hours":len(common),"common_core_by_year":dict(Counter(t.year for t in common)),"archives":rows,"cross_station":cross,"status":"manual_semantic_review_required"}
    (out/"quality_report.json").write_text(json.dumps(summary,indent=2))
    print("CROSS_STATION",json.dumps(cross),flush=True)
    print("COMMON_CORE",len(common),flush=True)
    if any(r["duplicates"] or r["raw_errors"] for r in rows): raise SystemExit("structural integrity failure")
if __name__=="__main__": main(*(Path(x) for x in sys.argv[1:]))
