"""WP20: local, trusted-artifact retrospective inference; no live forecasts."""
import json
import math
from pathlib import Path
import pandas as pd
import joblib
try:
    from .hourly_real_training import require_release, load_bundle, digest
except ImportError:
    from hourly_real_training import require_release, load_bundle, digest

FIELDS=("TT_TU","RF_TU")

class Replay:
    """Load only operator-trusted GitHub artifacts, never user-uploaded joblib."""
    def __init__(self,features,experiments,approval,delay=2):
        require_release(features,approval)
        self.delay=delay
        self.f,self.y,self.s=load_bundle(features,delay)
        manifest_hash=digest(Path(features)/"manifest.json")
        self.models={}
        for path in sorted(Path(experiments).rglob("result.json")):
            meta=json.loads(path.read_text())
            if meta["delay"]!=delay: continue
            field,h=meta["field"],meta["horizon"]
            key=(field,h)
            if field not in FIELDS or type(h) is not int or not 1<=h<=12 or key in self.models:
                raise ValueError("invalid or duplicate model")
            if meta["status"]!="RETROSPECTIVE_ASSUMED_DELAY_NOT_OPERATIONAL" or meta["manifest_sha256"]!=manifest_hash:
                raise ValueError("model provenance mismatch")
            modelpath=path.parent/"model.joblib"
            if digest(modelpath)!=meta["model_sha256"]:
                raise ValueError("model checksum mismatch")
            # Hash consistency is not authentication: operator must trust source.
            m=joblib.load(modelpath)
            if (m["field"],m["horizon"],m["delay"])!=(field,h,delay) or m["variant"]!=meta["selected_variant"]:
                raise ValueError("model metadata mismatch")
            if not m["columns"] or len(set(m["columns"]))!=len(m["columns"]) or not set(m["columns"])<=set(self.f.columns):
                raise ValueError("model columns mismatch")
            if not math.isfinite(m["radius"]) or m["radius"]<0:
                raise ValueError("invalid calibration radius")
            self.models[key]=(m,meta["model_sha256"])
        if set(self.models)!={(f,h) for f in FIELDS for h in range(1,13)}:
            raise ValueError("24 models required for replay")
        eligible=self.s.eq("test").all(axis=1)
        for field in FIELDS:
            eligible &= self.f[f"03379_{field}_lag0"].notna()
            for h in range(1,13): eligible &= self.y[f"{field}_h{h:02d}"].notna()
        self.eligible=self.f.index[eligible]
        if not len(self.eligible): raise ValueError("no complete retrospective issue")

    def predict(self,issue=None):
        t=self.eligible[0] if issue is None else pd.Timestamp(issue)
        if t.tzinfo is None or t not in self.eligible:
            raise ValueError("issue must be an eligible aware retrospective timestamp")
        t=t.tz_convert("UTC")
        rows=[]
        for h in range(1,13):
            row={"horizon_hours":h,"target_time_utc":(t+pd.Timedelta(hours=h)).isoformat()}
            for field,prefix,unit in (("TT_TU","temperature","c"),("RF_TU","humidity","pct")):
                m,checksum=self.models[field,h]
                raw=float(m["model"].predict(self.f.loc[[t],m["columns"]])[0])
                if not math.isfinite(raw): raise ValueError("nonfinite prediction")
                lo,hi=raw-m["radius"],raw+m["radius"]
                point=raw
                if field=="RF_TU":
                    point=min(100,max(0,raw))
                    lo=min(100,max(0,lo));hi=min(100,max(0,hi))
                key="temperature_c" if field=="TT_TU" else "relative_humidity_pct"
                row.update({key:point,prefix+"_lower_"+unit:lo,prefix+"_upper_"+unit:hi,
                            key+"_raw":raw,key+"_observed":float(self.y.at[t,f"{field}_h{h:02d}"]),
                            prefix+"_model_sha256":checksum})
            rows.append(row)
        return {"schema_version":1,"status":"retrospective_replay",
                "issue_time_utc":t.isoformat(),"assumed_delay_hours":self.delay,
                "interval_type":"validation_residual_interval_not_operational",
                "production_ready":False,"forecasts":rows}
