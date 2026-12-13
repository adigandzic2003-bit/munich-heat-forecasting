"""WP24 integration: replay captured real DWD windows with frozen real models.

Outputs are diagnostic only. Capture completion is not nominal issue time and
retrospective availability has not been established. Never publish this output.
"""
import argparse,json,math
from datetime import datetime,timedelta
from pathlib import Path
import pandas as pd
from scripts.hourly_live_inference import issue_features,load_models,predict
from scripts.hourly_real_training import digest

def run(capture,archive,out,approval="docs/v2/core_release.json"):
    capture,archive,out=map(Path,(capture,archive,out))
    bridge=capture/"bridge-evidence"
    report=json.loads((bridge/"report.json").read_text())
    if report["status"]!="CANDIDATE_BRIDGE_NOT_OPERATIONAL" or report["production_ready"] is not False:
        raise ValueError("unexpected source status")
    issue=pd.Timestamp(report["nominal_issue_utc"])
    captured=pd.Timestamp(report["capture_completed_utc"])
    if issue.tzinfo is None or captured.tzinfo is None or not issue<=captured<issue+pd.Timedelta(hours=1):
        raise ValueError("invalid capture clock")
    for station,files in report["sources"].items():
        for name,meta in files.items():
            if "sha256" in meta and digest(bridge/f"{station}_{name}.zip")!=meta["sha256"]:
                raise ValueError("source hash mismatch")
    out.mkdir(parents=True,exist_ok=False)
    summary={"status":"REAL_CAPTURE_CANDIDATE_NOT_OPERATIONAL","production_ready":False,
             "source_report_sha256":digest(bridge/"report.json"),"capture_completed_utc":captured.isoformat(),
             "nominal_issue_utc":issue.isoformat(),"scenarios":{}}
    conditions_file=capture/"poi-evidence"/"report.json"
    if conditions_file.exists():
        conditions=json.loads(conditions_file.read_text())
        if digest(conditions_file.parent/"source.csv")!=conditions["sha256"]:raise ValueError("POI hash mismatch")
        summary["current_conditions_diagnostic"]=conditions["current_conditions"]
    for delay in (1,2,6):
        scenario=report["scenarios"][str(delay)]
        if not scenario["complete"]: raise ValueError(f"incomplete captured window: {delay}")
        p=bridge/f"candidate_observations_d{delay}.json"
        raw=json.loads(p.read_text())
        rows={s:{pd.Timestamp(t):tuple(v) for t,v in values.items()} for s,values in raw.items()}
        f=issue_features(rows,issue,delay)
        if len(f.columns)!=scenario["feature_columns"] or not all(math.isfinite(float(v)) for v in f.iloc[0]): raise ValueError("invalid real features")
        models=load_models(archive/"features",archive/"experiments",approval,delay)
        result=predict(f,models,issue,delay)
        result.update(capture_completed_utc=captured.isoformat(),input_sha256=digest(p),source_report_sha256=summary["source_report_sha256"])
        target=out/f"candidate_d{delay}.json"
        target.write_text(json.dumps(result,indent=2,allow_nan=False))
        summary["scenarios"][str(delay)]={"models":len(models),"features":len(f.columns),"horizons":len(result["forecasts"]),"sha256":digest(target)}
        print("REAL_CAPTURE_VERIFIED",delay,len(models),len(f.columns),len(result["forecasts"]),flush=True)
    (out/"summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False))
    return summary

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for arg in ("capture","archive","out"):p.add_argument("--"+arg,required=True)
    a=p.parse_args();run(a.capture,a.archive,a.out)
