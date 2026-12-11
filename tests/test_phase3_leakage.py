import numpy as np
import pandas as pd
import pytest
from heat_forecasting.config import load_config
from heat_forecasting.features import make_feature_table, feature_columns
from heat_forecasting.models import chronological_splits
from heat_forecasting.research_validation import audit_research_design


@pytest.mark.parametrize("lag", [1, 2, 4])
def test_future_weather_mutation_cannot_change_existing_features(lag):
    cfg = load_config("configs/default.yaml")
    cfg["project"]["reporting_lag_days"] = lag
    cfg["data"].update(start_date="2020-01-01", end_date="2020-03-01")
    dates = pd.date_range("2020-01-01", "2020-03-01")
    obs = pd.concat([pd.DataFrame({"date": dates, "station_id": sid,
                     "tmax_c": np.arange(len(dates), dtype=float)})
                     for sid in cfg["data"]["stations"]], ignore_index=True)
    origin = pd.Timestamp("2020-02-01")
    cutoff = origin - pd.Timedelta(days=lag)
    modified = obs.copy()
    modified.loc[modified.date > cutoff, "tmax_c"] += 1000
    a, _ = make_feature_table(obs, cfg)
    b, _ = make_feature_table(modified, cfg)
    cols = feature_columns(a)
    pd.testing.assert_frame_equal(
        a.loc[a.forecast_origin <= origin, cols].reset_index(drop=True),
        b.loc[b.forecast_origin <= origin, cols].reset_index(drop=True))


@pytest.mark.parametrize("lag,horizon", [(1, 1), (2, 1), (1, 3)])
def test_split_label_embargo(lag, horizon):
    cfg = load_config("configs/default.yaml")
    cfg["project"].update(reporting_lag_days=lag, horizon_days=horizon)
    dates = pd.date_range("2019-12-20", "2023-01-10")
    frame = pd.DataFrame({"target_date": dates,
                          "forecast_origin": dates - pd.Timedelta(days=horizon)})
    parts = chronological_splits(frame, cfg)
    for previous, following in [("train", "validation"), ("validation", "test")]:
        cutoff = parts[following].forecast_origin.min() - pd.Timedelta(days=lag)
        assert parts[previous].target_date.max() == cutoff
    assert parts["test"].target_date.min() == pd.Timestamp("2023-01-01")


def test_audit_rejects_unavailable_training_labels():
    cfg = load_config("configs/default.yaml")
    dates = pd.date_range("2019-12-20", "2023-01-10")
    frame = pd.DataFrame({"target_date": dates,
                          "forecast_origin": dates - pd.Timedelta(days=1)})
    parts = chronological_splits(frame, cfg)
    preds = parts["test"].copy()
    for col in ["random_forest", "ablation_no_neighbors", "heat_probability", "heat_alert"]:
        preds[col] = 1
    assert audit_research_design(parts, preds, cfg, feature_table=frame)["training_labels_available_at_split_boundaries"]
    parts["validation"] = pd.concat([parts["validation"], frame.loc[frame.target_date == "2022-12-31"]])
    with pytest.raises(AssertionError):
        audit_research_design(parts, preds, cfg, feature_table=frame)
