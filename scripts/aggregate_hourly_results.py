"""WP19: aggregate complete retrospective experiment artifacts; never infer live readiness."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import pandas as pd

EXPECTED={(d,f,h) for d in (1,2,6) for f in ("TT_TU","RF_TU") for h in range(1,13)}
MODELS={"persistence","climatology","ml_local","ml_plain","ml_physics"}
def sha(path):
    digest=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): digest.update(chunk)
    return digest.hexdigest()

def collect(root, manifest_hash):
    seen=set(); scores=[]; ablations=[]; inventory=[]
    for path in sorted(Path(root).rglob("result.json")):
        x=json.loads(path.read_text())
        key=(x["delay"],x["field"],x["horizon"])
        if key not in EXPECTED or key in seen: raise ValueError("unexpected or duplicate experiment")
        if x["status"]!="RETROSPECTIVE_ASSUMED_DELAY_NOT_OPERATIONAL" or x["manifest_sha256"]!=manifest_hash: raise ValueError("unapproved result provenance")
        for file,field in (("model.joblib","model_sha256"),("predictions.parquet","predictions_sha256")):
            if sha(path.parent/file)!=x[field]: raise ValueError("artifact hash mismatch")
        if set(x["paired_ablations"])!={"physics_minus_plain","airport_minus_local"}:
            raise ValueError("incomplete paired comparison")
        if x["winner"] not in {"ridge","forest","hist"} or x["selected_variant"] not in {"plain","physics"}:
            raise ValueError("invalid model selection metadata")
        if set(x["test"])!=MODELS: raise ValueError("incomplete model comparison")
        seen.add(key)
        base=dict(delay=key[0],field=key[1],horizon=key[2])
        for name,m in x["test"].items():
            if m["n"]!=x["sample_counts"]["test"] or not all(math.isfinite(m[k]) for k in ("mae","rmse","bias","empirical_coverage")): raise ValueError("invalid test scores")
            scores.append({**base,"model":name,**{k:m[k] for k in ("n","mae","rmse","bias","empirical_coverage","mean_interval_width")}})
        for name,m in x["paired_ablations"].items():
            if m is None or len(m["ci95"])!=2 or not all(math.isfinite(v) for v in [m["delta_mae"],*m["ci95"]]) or m["ci95"][0]>m["ci95"][1] or m["blocks"]<2: raise ValueError("invalid paired uncertainty")
            ablations.append({**base,"comparison":name,"delta_mae":m["delta_mae"],"lower":m["ci95"][0],"upper":m["ci95"][1],"blocks":m["blocks"]})
        inventory.append({**base,"winner":x["winner"],"variant":x["selected_variant"],"model_sha256":x["model_sha256"]})
    if seen!=EXPECTED: raise ValueError(f"incomplete matrix: {len(seen)}/72")
    return pd.DataFrame(scores),pd.DataFrame(ablations),pd.DataFrame(inventory)

def main():
    p=argparse.ArgumentParser();p.add_argument("--root",required=True);p.add_argument("--approval",default="docs/v2/core_release.json");p.add_argument("--out",required=True);a=p.parse_args()
    approval=json.loads(Path(a.approval).read_text())
    if approval["status"]!="REVIEWED_RETROSPECTIVE_CORE_APPROVED": raise ValueError("approval missing")
    scores,ablations,inventory=collect(a.root,approval["feature_manifest_sha256"])
    out=Path(a.out);out.mkdir(parents=True,exist_ok=False)
    scores.to_csv(out/"scores.csv",index=False);ablations.to_csv(out/"ablations.csv",index=False);inventory.to_csv(out/"model_inventory.csv",index=False)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    for (field,delay),group in scores.groupby(["field","delay"]):
        fig,ax=plt.subplots()
        for name,g in group.groupby("model"): ax.plot(g.horizon,g.mae,marker="o",label=name)
        ax.set(xlabel="Lead hours",ylabel="MAE (°C)" if field=="TT_TU" else "MAE (percentage points)",title=f"Retrospective {field}, assumed delay {delay} h");ax.legend();fig.tight_layout();fig.savefig(out/f"{field}_{delay}.png");plt.close(fig)
    (out/"summary.json").write_text(json.dumps({"status":"RETROSPECTIVE_NOT_OPERATIONAL","experiments":len(inventory),"score_rows":len(scores),"paired_rows":len(ablations)},indent=2))
if __name__=="__main__": main()
