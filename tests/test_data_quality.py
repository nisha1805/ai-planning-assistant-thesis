import pathlib
import pandas as pd
import pytest

import app_thesis as app  # importing is safe: main() only runs under __main__

DATA = pathlib.Path(__file__).resolve().parents[1] / "data"
KEY = ["store_id", "item_id", "year_month"]


@pytest.fixture(scope="module")
def clean():
    return pd.read_csv(DATA / "thesis_demand_clean.csv")


@pytest.fixture(scope="module")
def dirty():
    return pd.read_csv(DATA / "thesis_demand_dirty.csv")


def test_clean_file_raises_no_flags(clean):
    assert app.scan_data_quality(clean) == []


def test_typo_categories_are_flagged_not_fixed(dirty):
    types = {i["type"]: i for i in app.scan_data_quality(dirty)}
    assert "probable_typo_categories" in types
    assert "HOBIES" in types["probable_typo_categories"]["description"]
    cleaned, _ = app.clean_dataframe(dirty)
    assert {"HOBIES", "HOUSHOLD"} <= set(cleaned["cat_id"].unique())  # documented limitation


def test_sequential_codes_are_not_typos(clean):
    assert app.find_probable_typo_categories(clean) == {}
    df = pd.DataFrame({"dept": ["FOODS_2"] * 10 + ["FOODS_3"] * 100})
    assert app.find_probable_typo_categories(df) == {}


def test_revenue_mismatch_catches_outlier(dirty):
    m = app.find_revenue_mismatches(dirty)
    assert m["count"] > 0 and m["largest"] == pytest.approx(10952.0)


def test_revenue_check_skipped_when_columns_absent():
    assert app.find_revenue_mismatches(pd.DataFrame({"a": [1, 2], "b": [3, 4]})) is None


def test_whitespace_variants_are_deduplicated():
    df = pd.DataFrame({"store": ["CA_1", " CA_1 "], "units": [5, 5]})
    cleaned, _ = app.clean_dataframe(df)
    assert len(cleaned) == 1
