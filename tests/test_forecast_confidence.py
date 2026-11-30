import numpy as np
import pandas as pd
import app_thesis as app


def _series(values):
    return pd.DataFrame({"month": pd.date_range("2024-01-01", periods=len(values), freq="MS").strftime("%Y-%m"),
                         "units": values})


def test_clean_trend_with_enough_history_stays_high_confidence():
    r = app.tool_forecast_simple(_series(list(range(10, 34, 2))), "month", "units")
    assert r["r_squared"] > 0.95 and r["confidence"] == "high"


def test_noisy_series_is_downgraded_despite_enough_history():
    rng = np.random.default_rng(1)
    r = app.tool_forecast_simple(_series(rng.integers(50, 150, size=14)), "month", "units")
    assert r["r_squared"] < 0.3 and r["confidence"] == "medium"
    assert "Weak linear fit" in r["confidence_note"]


def test_repo_data_revenue_forecast_is_not_called_good():
    d = pd.read_csv(app.SAMPLE_DATA_PATH)
    r = app.tool_forecast_simple(d, "year_month", "total_revenue")
    assert r["historical_periods"] == 13 and r["confidence"] != "high"
