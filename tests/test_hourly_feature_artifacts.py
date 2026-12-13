import unittest
import numpy as np
import pandas as pd
from scripts.build_hourly_feature_artifacts import feature_bundle, calendar_features

class BundleTests(unittest.TestCase):
    def setUp(self):
        ix=pd.date_range("2019-12-30",periods=100,freq="h",tz="UTC")
        self.wide=pd.DataFrame({f"{s}_{v}":np.arange(100,dtype=float)*0.1+base for s in ("03379","01262") for v,base in (("TT_TU",0),("RF_TU",50))},index=ix)
    def test_calendar(self):
        c=calendar_features(self.wide.index)
        self.assertTrue(c.city_solar_elevation_deg.between(-90,90).all())
        self.assertTrue(np.allclose(c.season_sin**2+c.season_cos**2,1))
    def test_all_horizons_and_embargo(self):
        f,y,s=feature_bundle(self.wide,2)
        self.assertEqual(y.shape[1],24)
        self.assertEqual(s.shape[1],12)
        for h in range(1,13):
            label=f"h{h:02d}"
            pd.testing.assert_series_equal(y[f"TT_TU_{label}"],self.wide["03379_TT_TU"].shift(-h),check_names=False)
            train=s.index[s[label].eq("train")]
            self.assertTrue((train+pd.Timedelta(hours=h+2)<pd.Timestamp("2020-01-01T00:00:00Z")).all())
    def test_future_invariance(self):
        for d in (1,2,6):
            f,_,_=feature_bundle(self.wide,d)
            changed=self.wide.copy()
            changed.iloc[50-d+1:]=0
            g,_,_=feature_bundle(changed,d)
            pd.testing.assert_frame_equal(f.iloc[:51],g.iloc[:51])
