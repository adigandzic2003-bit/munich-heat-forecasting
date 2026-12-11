"""WP05 staging only: lossless station-hour alignment, not training-ready."""
import hashlib, json, sys, zipfile
from pathlib import Path
import pandas as pd

def build(root,manifest_path,out):
    manifest=json.loads(manifest_path.read_text())
    if json.loads((root/"manifest.json").read_text())!=manifest: raise ValueError("manifest mismatch")
    index=pd.date_range("2009-01-01","2026-01-01",freq="h",inclusive="left",tz="UTC")
    frames=[]; evidence=[]
    for station in ("03379","01262"):
        frame=pd.DataFrame(index=index)
        for e in manifest["archives"]:
            if e["station"]!=station: continue
            group=e["group"]
            path=root/"raw"/group/e["url"].rsplit("/",1)[1]
            data=path.read_bytes()
            if len(data)!=e["bytes"] or hashlib.sha256(data).hexdigest()!=e["sha256"]: raise ValueError("hash mismatch")
            with zipfile.ZipFile(path) as z:
                if z.testzip(): raise ValueError("CRC")
                names=[n for n in z.namelist() if Path(n).name.startswith("produkt_") and n.endswith(".txt")]
                if len(names)!=1: raise ValueError("product count")
                with z.open(names[0]) as f: raw=pd.read_csv(f,sep=";",encoding="latin1",dtype=str,keep_default_na=False)
            raw.columns=raw.columns.str.strip()
            raw=raw.apply(lambda s:s.str.strip())
            if not raw.STATIONS_ID.str.zfill(5).eq(station).all(): raise ValueError("wrong station")
            ts=pd.to_datetime(raw.pop("MESS_DATUM"),format="%Y%m%d%H",utc=True,errors="raise")
            raw.index=ts
            raw=raw.loc[(raw.index>=index[0])&(raw.index<=index[-1])]
            if raw.index.has_duplicates: raise ValueError("duplicate timestamps")
            raw=raw.drop(columns=["STATIONS_ID","eor"])
            raw=raw.add_prefix(group+"__").astype("string")
            raw[group+"__row_present"]=True
            frame=frame.join(raw,how="left",validate="one_to_one")
            frame[group+"__row_present"]=frame[group+"__row_present"].fillna(False).astype(bool)
            # Exact string reconciliation: preserve sentinel, special and categorical codes.
            for col in raw.columns:
                if col.endswith("__row_present"): continue
                pd.testing.assert_series_equal(frame.loc[raw.index,col],raw[col],check_names=True,check_freq=False)
            evidence.append({"station":station,"group":group,"source_rows":len(raw),"sha256":e["sha256"]})
        frame["station_id"]=station
        frames.append(frame.rename_axis("reference_time_utc").reset_index())
    result=pd.concat(frames,ignore_index=True)
    if len(result)!=298032 or result.duplicated(["station_id","reference_time_utc"]).any(): raise ValueError("grid integrity")
    out.mkdir(parents=True,exist_ok=False)
    p=out/"station_hour_staging.parquet"
    result.to_parquet(p,index=False)
    pd.testing.assert_frame_equal(pd.read_parquet(p),result)
    (out/"reconciliation.json").write_text(json.dumps({"rows":len(result),"columns":list(result.columns),"sources":evidence,"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"status":"staging_not_training_ready"},indent=2))
    audit_typed_core(result,out)
    audit_feature_alignment(result,out)
    print("STAGING_VERIFIED",len(result),len(result.columns),flush=True)
def audit_typed_core(staging,out):
    """Diagnostic conversion only. Preserve raw staging and do not authorize fitting."""
    core=staging[["station_id","reference_time_utc","air_temperature__row_present"]].copy()
    evidence=[]
    for field,lo,hi in (("TT_TU",-40,50),("RF_TU",0,100)):
        raw=staging["air_temperature__"+field]
        present=core["air_temperature__row_present"]
        if raw[~present].notna().any() or raw[present].isna().any():
            raise ValueError("source presence mismatch: "+field)
        numeric=pd.to_numeric(raw,errors="raise").astype("float64")
        sentinel=numeric.eq(-999)
        typed=numeric.mask(sentinel)
        if not typed.isna().eq(~present|sentinel).all():
            raise ValueError("unaccounted missing values: "+field)
        if (~typed.dropna().between(lo,hi)).any():
            raise ValueError("outside diagnostic domain: "+field)
        core[field]=typed
        for station in core.station_id.unique():
            mask=core.station_id.eq(station)
            evidence.append({"station":station,"field":field,
                "rows":int(mask.sum()),"absent_rows":int((mask&~present).sum()),
                "sentinel_rows":int((mask&sentinel).sum()),
                "valid_rows":int((mask&typed.notna()).sum())})
    p=out/"core_typed_diagnostic.parquet"
    core.to_parquet(p,index=False)
    pd.testing.assert_frame_equal(pd.read_parquet(p),core)
    (out/"core_typed_reconciliation.json").write_text(json.dumps({
        "status":"diagnostic_only_semantic_gate_open","counts":evidence,
        "sha256":hashlib.sha256(p.read_bytes()).hexdigest()},indent=2))
    print("CORE_TYPED_DIAGNOSTIC_VERIFIED",len(core),json.dumps(evidence),flush=True)

def audit_feature_alignment(staging,out):
    """WP07 diagnostic only: reconcile all horizons against raw reference grid."""
    from hourly_features import typed_core, build_features, CORE
    wide=typed_core(staging)
    core=pd.read_parquet(out/"core_typed_diagnostic.parquet")
    for field in CORE:
        for station in ("03379","01262"):
            expected=core.loc[core.station_id.eq(station)].set_index("reference_time_utc")[field]
            pd.testing.assert_series_equal(wide[station+"_"+field],expected,check_names=False,check_freq=False)
    evidence=[]
    for delay in (1,2,6):
        features,targets=build_features(wide,delay)
        for field in CORE:
            for station in ("03379","01262"):
                pd.testing.assert_series_equal(features[f"{station}_{field}_lag0"],wide[f"{station}_{field}"].shift(delay),check_names=False)
            for h in range(1,13):
                label=targets[f"{field}_h{h:02d}"]
                pd.testing.assert_series_equal(label,wide[f"03379_{field}"].shift(-h),check_names=False)
                evidence.append({"delay":delay,"field":field,"horizon":h,"valid_labels":int(label.notna().sum())})
        cut=len(wide)//2
        changed=wide.copy()
        changed.iloc[cut-delay+1:]=0
        perturbed,_=build_features(changed,delay)
        pd.testing.assert_frame_equal(features.iloc[:cut+1],perturbed.iloc[:cut+1])
    (out/"feature_alignment_diagnostic.json").write_text(json.dumps({"status":"diagnostic_only_semantic_gate_open","checks":evidence},indent=2))
    print("FEATURE_ALIGNMENT_DIAGNOSTIC_VERIFIED",len(evidence),flush=True)

if __name__=="__main__": build(*(Path(x) for x in sys.argv[1:]))
