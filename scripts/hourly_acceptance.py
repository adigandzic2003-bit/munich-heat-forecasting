"""WP15: fail-closed acceptance report. A demo never implies scientific release."""
import argparse
import hashlib
import json
from pathlib import Path

REQUIRED = {
    "core_manifest": "core_manifest.json",
    "features": "features/manifest.json",
    "synthetic": "synthetic/results.json",
    "source": "source_probe.json",
}

def inspect(root):
    root=Path(root)
    checks={}
    documents={}
    for key,rel in REQUIRED.items():
        path=root/rel
        try:
            raw=path.read_bytes()
            obj=json.loads(raw)
            if not isinstance(obj,dict): raise ValueError("object required")
            documents[key]=obj
            checks[key]={"present":True,"sha256":hashlib.sha256(raw).hexdigest()}
        except (OSError,ValueError) as exc:
            checks[key]={"present":False,"error":type(exc).__name__}
    core=documents.get("core_manifest",{})
    features=documents.get("features",{})
    synthetic=documents.get("synthetic",{})
    source=documents.get("source",{})
    checks["core_manifest"]["expected_rows"]=core.get("rows")==298032
    scenarios=features.get("scenarios",[])
    checks["features"]["expected_delays"]=sorted(s.get("assumed_delay_hours",0) for s in scenarios)==[1,2,6]
    checks["features"]["expected_horizons"]=len(scenarios)==3 and all(set(s.get("splits",{}))=={f"h{h:02d}" for h in range(1,13)} for s in scenarios)
    checks["synthetic"]["explicitly_synthetic"]=synthetic.get("status")=="SYNTHETIC_ONLY_NOT_RESEARCH_EVIDENCE"
    checks["source"]["availability_verified"]=source.get("availability_verified") is True
    # No release can be inferred from these technical diagnostics. A reviewed
    # release contract and real evaluation are not implemented at this stage.
    return {"schema_version":1,"status":"NOT_RELEASED","scientific_ready":False,
            "production_ready":False,"checks":checks,"open_gates":[
                "WP04 measurement convention and anomaly adjudication",
                "WP05 scientific dataset approval",
                "WP06/07 verified real feature artifacts and approval",
                "WP08–11 actual empirical fitting, model persistence and evaluation",
                "WP12 operational source latency and stale fallback",
                "WP13 actual inference and WP14 deployment/browser acceptance",
                "Course scope approval and V1 corrected rerun"]}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--evidence",required=True)
    p.add_argument("--out",required=True)
    p.add_argument("--require-release",action="store_true")
    args=p.parse_args()
    result=inspect(args.evidence)
    Path(args.out).write_text(json.dumps(result,indent=2))
    print(result["status"])
    if args.require_release and not result["scientific_ready"]: raise SystemExit(1)

if __name__=="__main__": main()
