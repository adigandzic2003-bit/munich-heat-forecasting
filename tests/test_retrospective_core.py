import unittest
import pandas as pd
from scripts.build_retrospective_core import build_core

class CoreTests(unittest.TestCase):
    def setUp(self):
        self.index = pd.date_range("2020-01-01", periods=4, freq="h", tz="UTC")
        self.raw = pd.MultiIndex.from_product(
            [["03379", "01262"], self.index],
            names=["station_id", "reference_time_utc"]).to_frame(index=False)
        self.raw["air_temperature__row_present"] = True
        self.raw["air_temperature__QN_9"] = "3"
        self.raw["air_temperature__TT_TU"] = ["0","9","-999","20"] * 2
        self.raw["air_temperature__RF_TU"] = "50"

    def test_flags_and_gap(self):
        core = build_core(self.raw, self.index)
        self.assertEqual(len(core), 8)
        self.assertEqual(core.temperature_jump_flag.sum(), 2)
        self.assertEqual(core.concurrent_same_direction_jump.sum(), 2)
        self.assertEqual(core.TT_TU_status.tolist()[:4], ["valid","valid","sentinel","valid"])
        self.assertTrue(pd.isna(core.temperature_change_c.iloc[3]))

    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):
            build_core(pd.concat([self.raw,self.raw.iloc[:1]]), self.index)

    def test_missing_grid_rejected(self):
        with self.assertRaises(ValueError):
            build_core(self.raw.iloc[1:], self.index)

    def test_absence_preserved(self):
        self.raw.loc[0,"air_temperature__row_present"] = False
        for field in ["QN_9","TT_TU","RF_TU"]:
            self.raw.loc[0,"air_temperature__"+field] = None
        core = build_core(self.raw,self.index)
        self.assertEqual(core.TT_TU_status.iloc[0],"absent")

    def test_invalid_domain_rejected(self):
        self.raw.loc[0,"air_temperature__RF_TU"] = "101"
        with self.assertRaises(ValueError):
            build_core(self.raw,self.index)
