import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from guardrails import check_numbers_traceable, extract_answer_numbers

TOP = [{"tool": "top_n_analysis", "input": {"n": 3},
        "result": {"grand_total": 88924.55,
                   "rows": [{"label": "FOODS", "value": 46547.1, "pct_of_total": 52.3},
                            {"label": "HOUSEHOLD", "value": 36016.4, "pct_of_total": 40.5}]}}]


def test_exact_and_rounded_figures_pass():
    r = check_numbers_traceable("FOODS earns $46,547 (52.3% of revenue), HOUSEHOLD $36.0k.", TOP)
    assert r["ok"] and r["checked"] == 3


def test_invented_figure_is_flagged():
    r = check_numbers_traceable("FOODS earns $47,547 (52.3% of revenue).", TOP)
    assert not r["ok"] and r["unverified"] == ["$47,547"]


def test_derived_figure_is_flagged_by_default_and_accepted_when_opted_in():
    # 46,547.1 - 36,016.4 = 10,530.7 : not in the tool output, so strict mode flags it
    text = "FOODS beats HOUSEHOLD by $10,530.7."
    assert not check_numbers_traceable(text, TOP)["ok"]
    assert check_numbers_traceable(text, TOP, derived="amounts")["ok"]


def test_rounded_k_figure_has_tight_tolerance():
    assert check_numbers_traceable("HOUSEHOLD is $36.0k.", TOP)["ok"]
    assert not check_numbers_traceable("HOUSEHOLD is $37.0k.", TOP)["ok"]


def test_numbers_without_any_tool_call_fail():
    r = check_numbers_traceable("Revenue is $88,924.", [])
    assert r["no_tool_called"] and not r["ok"]


def test_answer_without_figures_is_ok_even_without_tool():
    assert check_numbers_traceable("I can't answer that from this dataset.", [])["ok"]


def test_dates_years_and_small_counts_are_ignored():
    toks = extract_answer_numbers("Top 3 stores between 2015-04 and 2016-04, in 2015.")
    assert toks == []


def test_error_results_are_not_a_source_of_figures():
    tc = [{"tool": "x", "input": {}, "result": {"error": "Column 'profit' not found."}}]
    assert not check_numbers_traceable("Profit was $1,200.", tc)["ok"]


def test_numbers_inside_tool_strings_count():
    tc = [{"tool": "forecast_simple", "input": {},
           "result": {"confidence_note": "Good confidence: 13 time periods of history"}}]
    assert check_numbers_traceable("The forecast rests on 13 time periods.", tc)["ok"]
