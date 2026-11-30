"""Answer-type labels for Digital Colleague.

Why: in the thesis interviews, 10 of 11 participants said they trust AI more for operational
tasks than for strategic judgments. The label tells the user what kind of answer they are looking at.

The label is chosen by a fixed rule from the tools that ran, not by the language model, so it
cannot be talked out of it. Exactly one label per answer. If several tools ran, the most cautious
label wins: estimate, then flag, then calculation.
"""
from __future__ import annotations

LABEL_CALC = "Calculation from your data"
LABEL_FLAG = "Flag to review"
LABEL_ESTIMATE = "Estimate, not a fact"
LABEL_NONE = "No calculation run"

TOOL_LABEL = {
    "top_n_analysis": LABEL_CALC,
    "compare_groups": LABEL_CALC,
    "filter_and_aggregate": LABEL_CALC,
    "trend_analysis": LABEL_CALC,
    "data_summary": LABEL_CALC,
    "detect_anomalies": LABEL_FLAG,
    "forecast_simple": LABEL_ESTIMATE,
}

_PRECEDENCE = [LABEL_ESTIMATE, LABEL_FLAG, LABEL_CALC]

GUIDANCE = {
    LABEL_CALC: "Computed from your file. Open the log and check it before you report it.",
    LABEL_FLAG: "Statistical flags, not errors. Review each case before acting on it.",
    LABEL_ESTIMATE: "A straight-line projection. Treat it as a rough direction, not a plan number.",
    LABEL_NONE: "No calculation backs this answer. Treat any figure in it as unconfirmed.",
}


def label_for_answer(tool_calls: list[dict] | None) -> str:
    """Return exactly one label. Unknown tool names are ignored; no known tool means LABEL_NONE."""
    labels = {TOOL_LABEL[tc["tool"]] for tc in (tool_calls or []) if tc.get("tool") in TOOL_LABEL}
    for label in _PRECEDENCE:
        if label in labels:
            return label
    return LABEL_NONE
