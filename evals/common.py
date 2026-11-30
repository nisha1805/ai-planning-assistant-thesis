"""Shared helpers for the eval scripts."""
import json
import logging
import pathlib
import sys
import warnings

warnings.filterwarnings("ignore")
logging.disable(logging.CRITICAL)
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import app_thesis as app  # noqa: E402  (importing is safe: main() only runs under __main__)

GOLD = json.loads((ROOT / "evals" / "gold_questions.json").read_text())
RESULTS = ROOT / "evals" / "results"
RESULTS.mkdir(exist_ok=True)


def get_path(obj, path: str):
    """'rows.0.label' -> obj['rows'][0]['label']"""
    for part in path.split("."):
        obj = obj[int(part)] if part.isdigit() else obj[part]
    return obj


def check_value(actual, check: dict) -> bool:
    if "equals" in check:
        return str(actual) == str(check["equals"])
    tol_abs = check.get("tol")
    exp = check["approx"]
    tol = tol_abs if tol_abs is not None else max(abs(exp) * 1e-6, 0.005)
    return actual is not None and abs(float(actual) - exp) <= tol
