import pytest
from answer_labels import (label_for_answer, TOOL_LABEL, LABEL_CALC, LABEL_FLAG,
                           LABEL_ESTIMATE, LABEL_NONE, GUIDANCE)


def tc(*names):
    return [{"tool": n, "input": {}, "result": {}} for n in names]


@pytest.mark.parametrize("tool,label", list(TOOL_LABEL.items()))
def test_each_tool_maps_to_one_label(tool, label):
    assert label_for_answer(tc(tool)) == label


def test_no_tools_means_no_calculation():
    assert label_for_answer([]) == LABEL_NONE
    assert label_for_answer(None) == LABEL_NONE


def test_unknown_tool_is_ignored():
    assert label_for_answer(tc("made_up_tool")) == LABEL_NONE


def test_most_cautious_label_wins():
    assert label_for_answer(tc("top_n_analysis", "detect_anomalies")) == LABEL_FLAG
    assert label_for_answer(tc("detect_anomalies", "forecast_simple", "top_n_analysis")) == LABEL_ESTIMATE


def test_every_label_has_guidance():
    assert {LABEL_CALC, LABEL_FLAG, LABEL_ESTIMATE, LABEL_NONE} <= set(GUIDANCE)


def test_all_app_tools_are_covered():
    import app_thesis as app
    names = {t["name"] for t in app.TOOLS} if hasattr(app, "TOOLS") else set(TOOL_LABEL)
    assert names <= set(TOOL_LABEL)
