"""WP24: offline candidate inference; publication deliberately disabled."""
import argparse,json,math
from pathlib import Path
import pandas as pd
import joblib
from scripts.hourly_features import build_features,STATIONS,CORE
from scripts.build_hourly_feature_artifacts import calendar_features
from scripts.hourly_real_training import digest,require_release,load_bundle

def issue_features(rows,issue,delay):
    t=pd.Timestamp(issue)
    if t.tzinfo is None or t!=t.floor("h") or delay not in (1,2,6): raise ValueError("invalid issue or delay")
    t=t.tz_convert("UTC")
    cutoff=t-pd.Timedelta(hours=delay)
    idx=pd.date_range(cutoff-pd.Timedelta(hours=24),t,freq="h")
    wide=pd.DataFrame(index=idx)
    for station in STATIONS:
        for i,field in enumerate(CORE):
            col=f"{station}_{field}"
            wide[col]=[rows.get(station,{}).get(k,(None,None))[i] if k<=cutoff else None for k in idx]
    wide=wide.astype(float)
    known=wide.loc[:cutoff]
    if known.isna().any().any(): raise ValueError("incomplete 25-hour input window")
    for col in known:
        lo,hi=(-40,50) if col.endswith("TT_TU") else (0,100)
        if not known[col].between(lo,hi).all(): raise ValueError("invalid input range")
    f,_=build_features(wide,delay)
    return f.join(calendar_features(idx)).loc[[t]]

def predict(f,models,issue,delay):
    t=pd.Timestamp(issue)
    if set(models)!={(v,h) for v in CORE for h in range(1,13)}: raise ValueError("24 models required")
    if len(f)!=1 or f.index[0]!=t: raise ValueError("issue mismatch")
    forecasts=[]
    for h in range(1,13):
        row={"horizon_hours":h,"target_time_utc":(t+pd.Timedelta(hours=h)).isoformat()}
        for field,prefix,unit in (("TT_TU","temperature","c"),("RF_TU","humidity","pct")):
            m,checksum=models[field,h]
            if (m["field"],m["horizon"],m["delay"])!=(field,h,delay): raise ValueError("model mismatch")
            cols=m["columns"]
            if not cols or len(set(cols))!=len(cols) or not set(cols)<=set(f.columns): raise ValueError("feature mismatch")
            raw=float(m["model"].predict(f[cols])[0]);radius=float(m["radius"])
            if not math.isfinite(raw) or not math.isfinite(radius) or radius<0: raise ValueError("invalid output")
            values=[raw,raw-radius,raw+radius]
            if field=="RF_TU": values=[min(100,max(0,v)) for v in values]
            row.update({("temperature_c" if field=="TT_TU" else "relative_humidity_pct"):values[0],prefix+"_lower_"+unit:values[1],prefix+"_upper_"+unit:values[2],prefix+"_model_sha256":checksum})
        forecasts.append(row)
    return {"schema_version":1,"status":"candidate_inference_not_for_publication","production_ready":False,"issue_time_utc":t.isoformat(),"assumed_delay_hours":delay,"interval_type":"retrospective_validation_residual_not_operational","forecasts":forecasts}

def load_models(features,experiments,approval,delay):
    require_release(features,approval)
    f,_,_=load_bundle(features,delay)
    manifest=digest(Path(features)/"manifest.json")
    models={}
    for path in sorted(Path(experiments).rglob("result.json")):
        m=json.loads(path.read_text())
        if m["delay"]!=delay: continue
        key=(m["field"],m["horizon"])
        if key in models or key not in {(v,h) for v in CORE for h in range(1,13)}: raise ValueError("invalid model key")
        p=path.parent/"model.joblib"
        if m["status"]!="RETROSPECTIVE_ASSUMED_DELAY_NOT_OPERATIONAL" or m["manifest_sha256"]!=manifest or digest(p)!=m["model_sha256"]: raise ValueError("artifact provenance mismatch")
        # Only trusted operator-provided artifacts. Checksums do not authenticate pickle.
        obj=joblib.load(p)
        if obj["variant"]!=m["selected_variant"] or not set(obj["columns"])<=set(f.columns): raise ValueError("artifact schema mismatch")
        models[key]=(obj,m["model_sha256"])
    return models

def main():
    p=argparse.ArgumentParser()
    for arg in ("observations","features","experiments","issue","out"):p.add_argument("--"+arg,required=True)
    p.add_argument("--approval",default="docs/v2/core_release.json")
    p.add_argument("--delay",type=int,choices=(1,2,6),default=2)
    a=p.parse_args()
    # Explicit offline candidate input, never a public live endpoint.
    raw=json.loads(Path(a.observations).read_text())
    rows={s:{pd.Timestamp(t):tuple(v) for t,v in values.items()} for s,values in raw.items()}
    f=issue_features(rows,a.issue,a.delay)
    result=predict(f,load_models(a.features,a.experiments,a.approval,a.delay),a.issue,a.delay)
    Path(a.out).write_text(json.dumps(result,indent=2,allow_nan=False))

if __name__=="__main__":main()
