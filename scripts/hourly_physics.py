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
