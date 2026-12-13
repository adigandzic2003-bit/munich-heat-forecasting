import unittest
import numpy as np
import pandas as pd
from scripts.hourly_ml_evaluation import metrics, interval_radius, climatology, evaluate_one, synthetic_wide, paired_mae_interval
from scripts.build_hourly_feature_artifacts import feature_bundle

class EvaluationTests(unittest.TestCase):
    def test_paired_interval(self):
        ix=pd.date_range("2020-01-01",periods=72,freq="h",tz="UTC")
        y=np.zeros(72)
        result=paired_mae_interval(y,np.ones(72)*2,np.ones(72),ix)
        self.assertEqual(result["delta_mae"],-1)
        self.assertEqual(result["ci95"],[-1,-1])
        self.assertEqual(result["blocks"],3)
    def test_metrics(self):
        self.assertEqual(metrics([1,2],[2,1])["mae"],1)
        self.assertEqual(metrics([1,2],[2,1])["bias"],0)
    def test_interval(self):
        self.assertEqual(interval_radius(np.zeros(20),np.arange(20)),18)
    def test_climatology_train_only(self):
        ix=pd.date_range("2020-01-01",periods=48,freq="h",tz="UTC")
        y=pd.Series(np.arange(48),index=ix)
        self.assertEqual(climatology(y,ix[:1],1)[0],12)
    def test_end_to_end_and_test_independence(self):
        f,y,s=feature_bundle(synthetic_wide(),2)
        a,p=evaluate_one(f,y,s,"RF_TU",12,2)
        changed=y.copy()
        changed.loc[s.h12.eq("test"),"RF_TU_h12"]+=5
        b,q=evaluate_one(f,changed,s,"RF_TU",12,2)
        self.assertEqual(a["winner"],b["winner"])
        for name in a["development"]:
            for metric in a["development"][name]:
                self.assertAlmostEqual(a["development"][name][metric],b["development"][name][metric],places=10)
        pd.testing.assert_frame_equal(p.drop(columns="observed"),q.drop(columns="observed"),check_exact=False,rtol=1e-10,atol=1e-10)
        self.assertTrue(p.ml_physics_projected.between(0,100).all())
