import unittest
import numpy as np
import pandas as pd
from scripts.hourly_features import build_features,split_masks,typed_core

class TestFeatures(unittest.TestCase):
    def setUp(self):
        self.idx=pd.date_range("2020-01-01",periods=100,freq="h",tz="UTC")
        self.w=pd.DataFrame({f"{s}_{v}":np.arange(100,dtype=float) for s in ("03379","01262") for v in ("TT_TU","RF_TU")},index=self.idx)
        self.w.loc[:,["03379_TT_TU","01262_TT_TU"]]=self.w[["03379_TT_TU","01262_TT_TU"]]/4
    def test_alignment(self):
        f,y=build_features(self.w,2)
        self.assertEqual(f.loc[self.idx[50],"03379_TT_TU_lag0"],12)
        self.assertEqual(y.loc[self.idx[50],"TT_TU_h12"],15.5)
        self.assertTrue(pd.isna(y.iloc[-1]["TT_TU_h01"]))
        self.assertEqual(y.shape[1],24)
    def test_future_perturbation(self):
        for d in (1,2,6):
            f,_=build_features(self.w,d)
            changed=self.w.copy(); changed.iloc[51-d:]=0
            g,_=build_features(changed,d)
            pd.testing.assert_frame_equal(f.iloc[:51],g.iloc[:51])
    def test_missing_not_filled(self):
        self.w.iloc[48,0]=np.nan
        f,_=build_features(self.w,2)
        self.assertTrue(pd.isna(f.loc[self.idx[50],"03379_TT_TU_lag0"]))
        self.assertTrue(pd.isna(f.loc[self.idx[50],"03379_TT_TU_mean3"]))
    def test_embargo(self):
        for h in range(1,13):
            m=split_masks(self.idx,self.idx[40],self.idx[75],h,2)
            self.assertTrue((self.idx[m["train"]]+pd.Timedelta(hours=h+2)<self.idx[40]).all())
            self.assertTrue((self.idx[m["validation"]]+pd.Timedelta(hours=h+2)<self.idx[75]).all())
            self.assertFalse((m["train"]&m["validation"]).any())
    def test_grid(self):
        with self.assertRaises(ValueError): build_features(self.w.drop(self.idx[5]),1)
        with self.assertRaises(ValueError): build_features(self.w,0)
    def test_typed_core(self):
        rows=[]
        for s in ("03379","01262"):
            for t in self.idx[:3]:
                rows.append(dict(station_id=s,reference_time_utc=t,air_temperature__TT_TU="-999",air_temperature__RF_TU="55"))
        x=pd.DataFrame(rows); w=typed_core(x)
        self.assertTrue(w["03379_TT_TU"].isna().all())
        self.assertEqual(w["01262_RF_TU"].iloc[0],55)
        x.loc[0,"air_temperature__TT_TU"]="bad"
        with self.assertRaises(ValueError): typed_core(x)
    def test_dst_utc_alignment(self):
        for start in ("2020-03-28","2020-10-24"):
            w=self.w.copy()
            w.index=pd.date_range(start,periods=len(w),freq="h",tz="UTC")
            f,y=build_features(w,2)
            for h in range(1,13):
                self.assertEqual(y.iloc[50][f"TT_TU_h{h:02d}"],w.iloc[50+h]["03379_TT_TU"])
            self.assertEqual(f.iloc[50]["03379_TT_TU_lag0"],w.iloc[48]["03379_TT_TU"])
            self.assertRaises(ValueError,build_features,w.tz_convert("Europe/Berlin"),2)
