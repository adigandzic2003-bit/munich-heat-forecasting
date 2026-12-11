import math
import unittest
from scripts.hourly_physics import dewpoint_c,vapor_pressure_hpa,wind_components,wind_direction_deg,constrain_prediction,plausibility_flags,solar_elevation_deg

class TestPhysics(unittest.TestCase):
    def test_saturation(self):
        for t in (-20,0,25,40):
            self.assertAlmostEqual(dewpoint_c(t,100),t)
    def test_dewpoint(self):
        self.assertAlmostEqual(dewpoint_c(20,50),9.255,places=2)
        for t in (-20,0,20,40):
            for rh in (1,10,50,100):
                self.assertLessEqual(dewpoint_c(t,rh),t+1e-8)
        self.assertTrue(math.isnan(dewpoint_c(20,0)))
        self.assertTrue(math.isnan(dewpoint_c(None,50)))
        with self.assertRaises(ValueError): dewpoint_c(20,110)
    def test_vapor(self):
        self.assertAlmostEqual(vapor_pressure_hpa(0,100),6.112)
        self.assertAlmostEqual(vapor_pressure_hpa(0,50),3.056)
    def test_wind(self):
        for d in (90,180,270,360):
            u,v=wind_components(5,d)
            self.assertAlmostEqual(math.hypot(u,v),5)
            self.assertAlmostEqual((wind_direction_deg(u,v)-d)%360,0,places=6)
        self.assertAlmostEqual(wind_components(5,90)[0],-5)
        self.assertEqual(wind_components(0,None),(0.,0.))
        self.assertTrue(math.isnan(wind_direction_deg(0,0)))
        with self.assertRaises(ValueError): wind_components(5,0)
    def test_constraints(self):
        self.assertEqual(constrain_prediction("relative_humidity_pct",110),(100.,True))
        self.assertEqual(constrain_prediction("precipitation_mm",-1),(0.,True))
        self.assertEqual(constrain_prediction("temperature_c",42),(42,False))
        self.assertEqual(constrain_prediction("precipitation_probability",.4),(.4,False))
        self.assertTrue(math.isnan(constrain_prediction("temperature_c",None)[0]))
        self.assertEqual(plausibility_flags(20,50,21),["dewpoint_above_temperature"])

    def test_solar_elevation(self):
        from datetime import datetime, timezone, timedelta
        utc = timezone.utc
        summer = datetime(2024, 6, 21, 11, tzinfo=utc)
        winter = datetime(2024, 12, 21, 11, tzinfo=utc)
        self.assertAlmostEqual(solar_elevation_deg(summer,48.14,11.58),65,delta=2)
        self.assertAlmostEqual(solar_elevation_deg(winter,48.14,11.58),18.4,delta=2)
        self.assertLess(solar_elevation_deg(summer.replace(hour=0),48.14,11.58),0)
        self.assertAlmostEqual(solar_elevation_deg(summer,48.14,11.58),
            solar_elevation_deg(summer.astimezone(timezone(timedelta(hours=2))),48.14,11.58))
        with self.assertRaises(ValueError):
            solar_elevation_deg(summer.replace(tzinfo=None),48.14,11.58)
        with self.assertRaises(ValueError):
            solar_elevation_deg(summer,91,11.58)
