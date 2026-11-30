import json
import pandas as pd
import pytest
import app_thesis as app
from audit_record import (build_record, dataset_fingerprint, verify_record, record_to_json, STATEMENT)


@pytest.fixture(scope="module")
def df():
    return pd.read_csv(app.SAMPLE_DATA_PATH)


def make(df, args=None, reviewer="A. Tester"):
    args = args or {"group_by": "cat_id", "metric": "total_revenue", "n": 3}
    res = app.execute_tool("top_n_analysis", args, df)
    calls = [{"tool": "top_n_analysis", "input": args, "result": res}]
    return build_record(question="Top category?", answer="FOODS", tool_calls=calls,
                        number_check={"ok": True}, label="Calculation from your data",
                        data_fingerprint=dataset_fingerprint(df), n_rows=len(df),
                        n_cols=df.shape[1], reviewer=reviewer)


def test_fingerprint_is_stable_and_sensitive(df):
    assert dataset_fingerprint(df) == dataset_fingerprint(df.copy())
    d2 = df.copy(); d2.iloc[0, d2.columns.get_loc("total_revenue")] += 1
    assert dataset_fingerprint(d2) != dataset_fingerprint(df)


def test_reviewer_name_required(df):
    for bad in ("", "   ", None):
        with pytest.raises(ValueError):
            make(df, reviewer=bad)


def test_record_is_json_and_states_limits(df):
    r = make(df)
    back = json.loads(record_to_json(r))
    assert back["reviewer"] == "A. Tester" and back["statement"] == STATEMENT
    assert "does not prove" in back["statement"]


def test_record_reproduces_on_same_data(df):
    out = verify_record(json.loads(record_to_json(make(df))), df, app.execute_tool)
    assert out["ok"] and out["data_matches"]


def test_changed_result_is_detected(df):
    r = json.loads(record_to_json(make(df)))
    r["calculations"][0]["result"]["rows"][0]["value"] += 100
    out = verify_record(r, df, app.execute_tool)
    assert not out["ok"] and not out["calls"][0]["reproduced"]


def test_different_data_is_detected(df):
    r = json.loads(record_to_json(make(df)))
    d2 = df.copy(); d2.iloc[0, d2.columns.get_loc("total_revenue")] += 1
    out = verify_record(r, d2, app.execute_tool)
    assert not out["data_matches"] and not out["ok"]


def test_failing_tool_counts_as_not_reproduced(df):
    r = json.loads(record_to_json(make(df)))
    def boom(*a): raise RuntimeError
    assert not verify_record(r, df, boom)["ok"]
