"""WP08–11 synthetic-only evaluation harness. Real-data gate intentionally closed."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
try:
    from .build_hourly_feature_artifacts import feature_bundle
except ImportError:
    from build_hourly_feature_artifacts import feature_bundle

def models():
    return {
        "ridge": lambda: make_pipeline(SimpleImputer(strategy="median",keep_empty_features=True),StandardScaler(),Ridge(alpha=10)),
        "forest": lambda: make_pipeline(SimpleImputer(strategy="median",keep_empty_features=True),RandomForestRegressor(n_estimators=24,max_depth=10,min_samples_leaf=8,n_jobs=1,random_state=42)),
        "hist": lambda: HistGradientBoostingRegressor(max_iter=60,max_leaf_nodes=15,random_state=42),
    }

def metrics(y,p):
    e=np.asarray(p)-np.asarray(y)
    return {"n":len(e),"mae":float(np.mean(abs(e))),"rmse":float(np.sqrt(np.mean(e**2))),"bias":float(np.mean(e))}

def climatology(train_y, index, horizon):
    # target hour of day, not issue hour; fallback only from training labels.
    hour=(train_y.index+pd.Timedelta(hours=horizon)).hour
    means=train_y.groupby(hour).mean()
    target_hour=(index+pd.Timedelta(hours=horizon)).hour
    return means.reindex(target_hour).fillna(train_y.mean()).to_numpy()

def interval_radius(y,p,coverage=.9):
    errors=np.sort(np.abs(np.asarray(y)-np.asarray(p)))
    k=int(np.ceil((len(errors)+1)*coverage))
    if k>len(errors): raise ValueError("insufficient calibration sample")
    return float(errors[k-1])

def block_interval(y,p,index,seed=42):
    # Resample whole UTC calendar days; serial dependence across days remains.
    errors=pd.Series(np.abs(np.asarray(y)-np.asarray(p)),index=index)
    daily=errors.groupby(index.floor("D")).agg(["sum","count"])
    if len(daily)<2: return None
    rng=np.random.default_rng(seed)
    sums=daily["sum"].to_numpy(); counts=daily["count"].to_numpy()
    samples=[]
    for _ in range(200):
        draw=rng.integers(0,len(daily),len(daily))
        samples.append(float(sums[draw].sum()/counts[draw].sum()))
    return [float(x) for x in np.quantile(samples,[.025,.975])]

def paired_mae_interval(y, plain, guided, index, seed=42):
    """Paired UTC-day bootstrap of guided minus plain absolute error."""
    delta=np.abs(np.asarray(guided)-np.asarray(y))-np.abs(np.asarray(plain)-np.asarray(y))
    days=pd.Series(delta,index=index).groupby(index.floor("D")).agg(["sum","count"])
    if len(days)<2: return None
    rng=np.random.default_rng(seed)
    sums=days["sum"].to_numpy(); counts=days["count"].to_numpy()
    values=[]
    for _ in range(500):
        draw=rng.integers(0,len(days),len(days))
        values.append(float(sums[draw].sum()/counts[draw].sum()))
    return {"delta_mae":float(delta.mean()),"ci95":[float(x) for x in np.quantile(values,[.025,.975])],"blocks":len(days)}

def evaluate_one(f,y,s,field,horizon,delay,artifact_path=None):
    """Common rows, train-only fit, early validation selection, late calibration."""
    if not f.index.equals(y.index) or not f.index.equals(s.index):
        raise ValueError("misaligned input")
    label=f"h{horizon:02d}"
    target=y[f"{field}_{label}"]
    persistence=f[f"03379_{field}_lag0"]
    eligible=target.notna() & persistence.notna()
    train=eligible & s[label].eq("train")
    val=eligible & s[label].eq("validation")
    test=eligible & s[label].eq("test")
    vi=f.index[val]
    if len(vi)<40: raise ValueError("insufficient validation")
    boundary=vi[len(vi)//2]
    select=val & (f.index+pd.Timedelta(hours=horizon+delay)<boundary)
    calibrate=val & (f.index>=boundary)
    if min(train.sum(),select.sum(),calibrate.sum(),test.sum())<20:
        raise ValueError("insufficient partition")
    physics=[c for c in f if any(k in c for k in ("dewpoint","vapor_pressure","solar","daylight"))]
    plain=[c for c in f if c not in physics]
    if not physics: raise ValueError("missing physics feature set")
    # Freeze all candidate models before test access. Match family and sample
    # across physics ablation; choose family on plain development MAE only.
    fitted={}
    dev={}
    for name,factory in models().items():
        model=factory().fit(f.loc[train,plain],target[train])
        fitted[name]=model
        dev[name]=metrics(target[select],model.predict(f.loc[select,plain]))
    winner=min(dev,key=lambda n:dev[n]["mae"])
    guided=models()[winner]().fit(f.loc[train],target[train])
    base=fitted[winner]
    local_cols=[c for c in plain if not c.startswith(("01262_","spatial_"))]
    local=models()[winner]().fit(f.loc[train,local_cols],target[train])
    predictors={
        "persistence": lambda mask:persistence[mask].to_numpy(),
        "climatology":lambda mask:climatology(target[train],f.index[mask],horizon),
        "ml_plain":lambda mask:base.predict(f.loc[mask,plain]),
        "ml_local":lambda mask:local.predict(f.loc[mask,local_cols]),
        "ml_physics":lambda mask:guided.predict(f.loc[mask]),
    }
    # Expanding-window development backtest: fixed winning family is NOT
    # independently selected in each fold; report as diagnostic only.
    backtest=[]
    ti=f.index[train]
    for fraction in (.6,.8):
        cutoff=ti[int(len(ti)*fraction)]
        end=ti[min(len(ti)-1,int(len(ti)*(fraction+.2)))]
        a=train & (f.index+pd.Timedelta(hours=horizon+delay)<cutoff)
        b=train & (f.index>=cutoff)&(f.index+pd.Timedelta(hours=horizon+delay)<end)
        if a.sum()<20 or b.sum()<20: continue
        model=models()[winner]().fit(f.loc[a,plain],target[a])
        backtest.append({"cutoff":str(cutoff),"end":str(end),"scores":metrics(target[b],model.predict(f.loc[b,plain]))})
    result={"field":field,"horizon":horizon,"delay":delay,"winner":winner,"development":dev,"backtest_diagnostic":backtest,
            "sample_counts":{k:int(m.sum()) for k,m in (("train",train),("selection",select),("calibration",calibrate),("test",test))},
            "test":{}}
    predictions=pd.DataFrame({"observed":target[test]},index=f.index[test])
    for name,predict in predictors.items():
        cp=predict(calibrate)
        radius=interval_radius(target[calibrate],cp)
        p=predict(test)
        observed=target[test].to_numpy()
        projected=np.clip(p,0,100) if field=="RF_TU" else p.copy()
        result["test"][name]={**metrics(observed,p),"projected":metrics(observed,projected),
            "projection_count":int(np.count_nonzero(projected!=p)),
            "mae_day_block_ci":block_interval(observed,p,f.index[test]),
            "nominal_coverage":.9,"empirical_coverage":float(np.mean(abs(observed-p)<=radius)),
            "interval_radius":radius,"mean_interval_width":2*radius}
        predictions[name]=p
        predictions[name+"_projected"]=projected
        predictions[name+"_lower"]=p-radius
        predictions[name+"_upper"]=p+radius
    result["paired_ablations"]={
        "physics_minus_plain":paired_mae_interval(predictions.observed,predictions.ml_plain,predictions.ml_physics,predictions.index),
        "airport_minus_local":paired_mae_interval(predictions.observed,predictions.ml_local,predictions.ml_plain,predictions.index),
    }
    if artifact_path is not None:
        import joblib
        # Select the deployment variant on early validation only, not test scores.
        variants={"plain":base,"physics":guided}
        cols={"plain":plain,"physics":list(f.columns)}
        scores={k:metrics(target[select],m.predict(f.loc[select,cols[k]]))["mae"] for k,m in variants.items()}
        choice=min(scores,key=scores.get)
        model=variants[choice]
        radius=interval_radius(target[calibrate],model.predict(f.loc[calibrate,cols[choice]]))
        joblib.dump({"model":model,"columns":cols[choice],"field":field,"horizon":horizon,"delay":delay,"radius":radius,"variant":choice},artifact_path,compress=3)
        result["selected_variant"]=choice
        result["variant_development_mae"]=scores
    return result,predictions

def synthetic_wide():
    rng=np.random.default_rng(42)
    # Disjoint short windows around existing split boundaries, reindexed to
    # a full calendar. Missing stretches are intentionally retained.
    ix=pd.date_range("2019-12-01","2023-02-01",freq="h",tz="UTC")
    t=np.arange(len(ix))
    keep=(ix<pd.Timestamp("2020-02-01T00:00Z")) | ((ix>=pd.Timestamp("2022-12-01T00:00Z")))
    temp=10+6*np.sin(2*np.pi*t/24)+rng.normal(0,1,len(t))
    wide=pd.DataFrame({"03379_TT_TU":temp,"01262_TT_TU":temp-1+rng.normal(0,.5,len(t)),
       "03379_RF_TU":70-temp+rng.normal(0,2,len(t)),"01262_RF_TU":72-temp+rng.normal(0,2,len(t))},index=ix)
    wide.loc[~keep]=np.nan
    return wide

def run_synthetic(out, horizons=range(1,13), delays=(1,2,6)):
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    wide=synthetic_wide()
    results=[]
    for d in delays:
        f,y,s=feature_bundle(wide,d)
        for h in horizons:
            for field in ("TT_TU","RF_TU"):
                result,pred=evaluate_one(f,y,s,field,h,d)
                results.append(result)
                pred.to_csv(out/f"synthetic_d{d}_{field}_h{h:02d}.csv")
    (out/"results.json").write_text(json.dumps({"status":"SYNTHETIC_ONLY_NOT_RESEARCH_EVIDENCE","results":results},indent=2,allow_nan=False))
    return results

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--synthetic",action="store_true")
    parser.add_argument("--smoke",action="store_true")
    parser.add_argument("--out",required=True)
    args=parser.parse_args()
    if not args.synthetic:
        parser.error("WP04/05 scientific release gate remains closed; real fitting disabled")
    run_synthetic(args.out,horizons=(1,12) if args.smoke else range(1,13),delays=(2,) if args.smoke else (1,2,6))
