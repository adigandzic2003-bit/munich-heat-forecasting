"""Pure physics-guided features, independent of data ingestion and training.

Inputs must already have verified units. Missing values propagate. Invalid
finite inputs raise ValueError rather than silently becoming training values.
"""
import math

def _finite(x):
    return x is not None and math.isfinite(x)

def dewpoint_c(temp_c, rh_pct):
    """Magnus approximation over liquid water; restricted to -40..50 C."""
    if not (_finite(temp_c) and _finite(rh_pct)): return math.nan
    if not -40 <= temp_c <= 50 or not 0 <= rh_pct <= 100:
        raise ValueError("outside supported temperature/RH domain")
    if rh_pct == 0: return math.nan
    a,b=17.62,243.12
    g=math.log(rh_pct/100)+a*temp_c/(b+temp_c)
    return b*g/(a-g)

def vapor_pressure_hpa(temp_c,rh_pct):
    if not (_finite(temp_c) and _finite(rh_pct)): return math.nan
    if not -40 <= temp_c <= 50 or not 0 <= rh_pct <= 100:
        raise ValueError("outside supported domain")
    return rh_pct/100*6.112*math.exp(17.62*temp_c/(243.12+temp_c))

def wind_components(speed_ms,direction_deg):
    """Meteorological FROM direction; eastward u, northward v."""
    if not _finite(speed_ms): return math.nan,math.nan
    if speed_ms<0: raise ValueError("negative wind speed")
    if speed_ms==0: return 0.,0.
    if not _finite(direction_deg): return math.nan,math.nan
    # DWD 0 may encode calm, not north. Require resolved non-calm code.
    if not 0<direction_deg<=360: raise ValueError("unresolved direction code")
    a=math.radians(direction_deg)
    return -speed_ms*math.sin(a),-speed_ms*math.cos(a)

def wind_direction_deg(u,v):
    if not (_finite(u) and _finite(v)) or math.hypot(u,v)<1e-10: return math.nan
    return math.degrees(math.atan2(-u,-v))%360 or 360.

def constrain_prediction(variable,value):
    """Explicit hard-bound projection; report both raw and projected outputs."""
    if not _finite(value): return math.nan,False
    if variable=="relative_humidity_pct": result=min(100.,max(0.,value))
    elif variable in ("wind_speed_ms","precipitation_mm"): result=max(0.,value)
    elif variable=="precipitation_probability": result=min(1.,max(0.,value))
    elif variable=="temperature_c": result=value
    else: raise ValueError("unsupported variable")
    return result,result!=value

def plausibility_flags(temp_c, rh_pct, dew_c):
    """Diagnostic flags, never automatic deletion or weather-class assignment."""
    flags=[]
    if _finite(rh_pct) and not 0<=rh_pct<=100: flags.append("rh_outside_bounds")
    if _finite(temp_c) and _finite(dew_c) and dew_c>temp_c+1e-8: flags.append("dewpoint_above_temperature")
    return flags


def solar_elevation_deg(timestamp, latitude_deg, longitude_deg):
    """Approximate geometric solar elevation; aware timestamp, east-positive longitude.

    NOAA fractional-year approximation. No refraction, terrain or cloud effects.
    Intended as a deterministic feature, not an observed sunshine measurement.
    """
    from datetime import timezone
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    if not (_finite(latitude_deg) and _finite(longitude_deg)):
        raise ValueError("finite coordinates required")
    if not -90 <= latitude_deg <= 90 or not -180 <= longitude_deg <= 180:
        raise ValueError("coordinates out of range")
    import calendar
    t = timestamp.astimezone(timezone.utc)
    hour = t.hour + t.minute / 60 + (t.second + t.microsecond / 1e6) / 3600
    days = 366 if calendar.isleap(t.year) else 365
    g = 2 * math.pi / days * (t.timetuple().tm_yday - 1 + (hour - 12) / 24)
    eq = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g)
                   - 0.014615 * math.cos(2*g) - 0.040849 * math.sin(2*g))
    dec = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g)
           - 0.006758 * math.cos(2*g) + 0.000907 * math.sin(2*g)
           - 0.002697 * math.cos(3*g) + 0.00148 * math.sin(3*g))
    angle = math.radians(((hour * 60 + eq + 4 * longitude_deg) % 1440) / 4 - 180)
    lat = math.radians(latitude_deg)
    sine = math.sin(lat)*math.sin(dec) + math.cos(lat)*math.cos(dec)*math.cos(angle)
    return math.degrees(math.asin(max(-1., min(1., sine))))
