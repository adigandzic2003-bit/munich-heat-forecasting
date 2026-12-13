import unittest
import tempfile
import json
from pathlib import Path
import pandas as pd
import numpy as np
import joblib
from sklearn.dummy import DummyRegressor
from scripts.hourly_replay import Replay
from scripts.hourly_real_training import digest

class ReplayTests(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); features=root/"features";features.mkdir()
            models=root/"models";models.mkdir()
            ix=pd.date_range("2023-01-02",periods=3,freq="h",tz="UTC")
            f=pd.DataFrame({"03379_TT_TU_lag0":[1.,2.,3.],"03379_RF_TU_lag0":[50.,60.,70.]},index=ix)
            y=pd.DataFrame({f"{field}_h{h:02d}":[2.,3.,4.] for field in ("TT_TU","RF_TU") for h in range(1,13)},index=ix)
            s=pd.DataFrame({f"h{h:02d}":["test"]*3 for h in range(1,13)},index=ix)
            scenario={"assumed_delay_hours":2,"rows":3,"files":{}}
            for name,frame in (("features",f),("targets",y),("splits",s)):
                path=features/f"delay_02_{name}.parquet";frame.to_parquet(path)
                scenario["files"][name]={"sha256":digest(path),"columns":list(frame.columns)}
            (features/"manifest.json").write_text(json.dumps({"scenarios":[scenario]}))
            mh=digest(features/"manifest.json")
            approval=root/"approval.json"
            approval.write_text(json.dumps({"status":"REVIEWED_RETROSPECTIVE_CORE_APPROVED","operational_ready":False,"feature_manifest_sha256":mh}))
            for field in ("TT_TU","RF_TU"):
                for h in range(1,13):
                    p=models/f"{field}_{h}";p.mkdir()
                    model=DummyRegressor(strategy="constant",constant=110 if field=="RF_TU" else 10).fit(f,np.zeros(3))
                    joblib.dump({"model":model,"columns":list(f.columns),"field":field,"horizon":h,"delay":2,"radius":3.,"variant":"plain"},p/"model.joblib")
                    (p/"result.json").write_text(json.dumps({"delay":2,"field":field,"horizon":h,"status":"RETROSPECTIVE_ASSUMED_DELAY_NOT_OPERATIONAL","manifest_sha256":mh,"model_sha256":digest(p/"model.joblib"),"selected_variant":"plain"}))
            replay=Replay(features,models,approval)
            result=replay.predict()
            self.assertEqual(len(result["forecasts"]),12)
            self.assertEqual(result["status"],"retrospective_replay")
            self.assertFalse(result["production_ready"])
            self.assertEqual(result["forecasts"][0]["relative_humidity_pct"],100)
            self.assertEqual(result["forecasts"][0]["relative_humidity_pct_raw"],110)
            with self.assertRaises(ValueError): replay.predict("2023-01-02")
            (models/"TT_TU_1"/"model.joblib").write_bytes(b"corrupt")
            with self.assertRaisesRegex(ValueError,"checksum"): Replay(features,models,approval)
