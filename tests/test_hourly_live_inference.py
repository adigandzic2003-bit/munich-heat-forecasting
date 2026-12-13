import unittest
import pandas as pd
from sklearn.dummy import DummyRegressor
from scripts.hourly_live_inference import issue_features,predict
from scripts.hourly_features import STATIONS,CORE

class LiveInferenceTests(unittest.TestCase):
    def setUp(self):
        self.t=pd.Timestamp("2026-12-13T12:00Z")
        self.rows={s:{self.t-pd.Timedelta(hours=i):(5.,80.) for i in range(2,27)} for s in STATIONS}
    def test_alignment_and_future_invariance(self):
        f=issue_features(self.rows,self.t,2)
        self.assertEqual(f.iloc[0]["03379_TT_TU_lag24"],5)
        for s in STATIONS:self.rows[s][self.t]=(40.,10.)
        pd.testing.assert_frame_equal(f,issue_features(self.rows,self.t,2))
    def test_missing(self):
        del self.rows["03379"][self.t-pd.Timedelta(hours=3)]
        with self.assertRaises(ValueError):issue_features(self.rows,self.t,2)
    def test_predictions(self):
        f=issue_features(self.rows,self.t,2)
        cols=["03379_TT_TU_lag0"]
        models={(v,h):({"model":DummyRegressor(strategy="constant",constant=110 if v=="RF_TU" else 7).fit(f[cols],[0]),"field":v,"horizon":h,"delay":2,"columns":cols,"radius":3},"fixture") for v in CORE for h in range(1,13)}
        x=predict(f,models,self.t,2)
        self.assertEqual(len(x["forecasts"]),12)
        self.assertFalse(x["production_ready"])
        self.assertEqual(x["forecasts"][0]["relative_humidity_pct"],100)
        self.assertEqual(x["forecasts"][-1]["target_time_utc"],(self.t+pd.Timedelta(hours=12)).isoformat())
        del models["TT_TU",1]
        with self.assertRaises(ValueError):predict(f,models,self.t,2)
