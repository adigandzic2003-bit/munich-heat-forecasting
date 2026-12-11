"""Retrospective feature construction, never proof of live availability.

Only explicitly approved instantaneous variables may enter this prototype.
Delay is an assumed scenario in integer hours, not observed DWD latency.
"""
import numpy as np
import pandas as pd

CORE=("TT_TU","RF_TU")
STATIONS=("03379","01262")
HOUR=pd.Timedelta(hours=1)

def typed_core(staging):
    cols=["station_id","reference_time_utc",*[f"air_temperature__{v}" for v in CORE]]
    x=staging[cols].copy()
    if not isinstance(x.reference_time_utc.dtype,pd.DatetimeTZDtype) or str(x.reference_time_utc.dt.tz)!="UTC":
        raise ValueError("UTC timestamps required")
    if x.reference_time_utc.isna().any() or x.duplicated(["station_id","reference_time_utc"]).any():
        raise ValueError("invalid keys")
    if set(x.station_id)!=set(STATIONS): raise ValueError("unexpected stations")
    for v in CORE:
        col="air_temperature__"+v
        raw=x[col]
        num=pd.to_numeric(raw,errors="raise").astype(float)
        num=num.mask(num.eq(-999))
        lo,hi=(-40,50) if v=="TT_TU" else (0,100)
        if ((num.notna()) & (~num.between(lo,hi))).any(): raise ValueError("unapproved numeric range")
        x[v]=num
    grid=pd.date_range(x.reference_time_utc.min(),x.reference_time_utc.max(),freq="h",tz="UTC")
    if not x.reference_time_utc.isin(grid).all(): raise ValueError("nonhourly timestamp")
    wide=x.pivot(index="reference_time_utc",columns="station_id",values=list(CORE)).reindex(grid)
    wide.columns=[f"{s}_{v}" for v,s in wide.columns]
    return wide

def build_features(wide,delay_hours):
    if type(delay_hours) is not int or delay_hours<1: raise ValueError("positive assumed reporting delay required")
    if not isinstance(wide.index,pd.DatetimeIndex) or str(wide.index.tz)!="UTC" or wide.index.has_duplicates or not wide.index.is_monotonic_increasing:
        raise ValueError("unique ordered UTC grid required")
    if len(wide)<2 or not (wide.index[1:]-wide.index[:-1]==HOUR).all(): raise ValueError("complete hourly grid required")
    if set(wide.columns)!={f"{s}_{v}" for s in STATIONS for v in CORE}: raise ValueError("unexpected columns")
    observed=wide.shift(delay_hours)
    features={}
    for col in observed:
        x=observed[col]
        for lag in (0,1,3,6,12,24):
            features[f"{col}_lag{lag}"]=x.shift(lag)
        for w in (3,6,12,24):
            features[f"{col}_mean{w}"]=x.rolling(w,min_periods=w).mean()
            features[f"{col}_change{w}"]=x-x.shift(w)
    for v in CORE:
        features[f"spatial_{v}"]=observed[f"03379_{v}"]-observed[f"01262_{v}"]
    for s in STATIONS:
        t=observed[f"{s}_TT_TU"]; rh=observed[f"{s}_RF_TU"]
        g=np.log(rh.where(rh>0)/100)+17.62*t/(243.12+t)
        features[f"{s}_dewpoint"]=243.12*g/(17.62-g)
        features[f"{s}_vapor_pressure"]=rh/100*6.112*np.exp(17.62*t/(243.12+t))
    hour=wide.index.hour.to_numpy()
    features["hour_sin"]=np.sin(2*np.pi*hour/24)
    features["hour_cos"]=np.cos(2*np.pi*hour/24)
    f=pd.DataFrame(features,index=wide.index)
    targets=pd.DataFrame({f"{v}_h{h:02d}":wide[f"03379_{v}"].shift(-h) for v in CORE for h in range(1,13)},index=wide.index)
    return f,targets

def split_masks(index,train_end,validation_end,horizon,delay_hours):
    """Exclusive UTC cutoffs. Embargo labels including assumed availability."""
    if type(horizon) is not int or not 1<=horizon<=12 or type(delay_hours) is not int or delay_hours<1:
        raise ValueError("invalid horizon or delay")
    a,b=pd.Timestamp(train_end),pd.Timestamp(validation_end)
    if a.tz is None or b.tz is None or a>=b: raise ValueError("ordered aware cutoffs required")
    available=index+(horizon+delay_hours)*HOUR
    return {"train":(index<a)&(available<a),"validation":(index>=a)&(index<b)&(available<b),"test":index>=b}
