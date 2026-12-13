"""WP22: final evidence inventory for retrospective research, not live release."""
import argparse
import json
from pathlib import Path
from scripts.aggregate_hourly_results import collect, sha
from scripts.hourly_real_training import require_release, load_bundle

def inspect(features,experiments,approval):
    require_release(features,approval)
    for d in (1,2,6): load_bundle(features,d)
    manifest=sha(Path(features)/"manifest.json")
    scores,ablations,inventory=collect(experiments,manifest)
    if (len(scores),len(ablations),len(inventory))!=(360,144,72):
        raise ValueError("unexpected evidence counts")
    return {"status":"RETROSPECTIVE_ARTIFACTS_COMPLETE_NOT_FINAL_RELEASE",
            "production_ready":False,"final_release":False,"manifest_sha256":manifest,
            "experiments":len(inventory),"score_rows":len(scores),"paired_rows":len(ablations),
            "models":inventory.to_dict("records"),
            "remaining_review":["real replay HTTP and browser acceptance","scientific interpretation and anomaly sensitivity","durable archive verification","operational availability and external course approval"]}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--features",required=True);p.add_argument("--experiments",required=True)
    p.add_argument("--approval",default="docs/v2/core_release.json");p.add_argument("--out",required=True)
    a=p.parse_args()
    Path(a.out).write_text(json.dumps(inspect(a.features,a.experiments,a.approval),indent=2,allow_nan=False))
