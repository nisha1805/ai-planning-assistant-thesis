"""Guardrails for Digital Colleague.

Pure Python, no Streamlit, so it can be tested and used by the eval harness.

check_numbers_traceable(): the AI is told to cite numbers from tool output.
This checks that it did. Every figure in the written answer must match
a value the tools returned (allowing for rounding, k/M/B suffixes, percent
signs) or be a simple derivation of two tool values (difference, sum, ratio,
percent change). Anything else is returned as "unverified" so the UI can warn
the user instead of silently trusting the text.

It is a heuristic, not a proof. See docs/failure-modes.md for what it can and
cannot catch.
"""
from __future__ import annotations

import itertools
import re

# $1,234.56 | 12.5% | 1.2M | 46.5k | 1234 | 0.75
_NUM_RE = re.compile(
    r"(?<![\w.])[-−]?\$?€?\d[\d,]*(?:\.\d+)?\s?(?:%|[kKmMbB](?![a-zA-Z]))?"
)
_DATE_RE = re.compile(r"\b(19|20)\d{2}-\d{2}(-\d{2})?\b")
_SUFFIX = {"k": 1e3, "m": 1e6, "b": 1e9}
_MAX_POOL = 30  # per tool call; keeps derived matches meaningful (a huge pool would match any number)


def _flatten_numbers(obj, out: list[float]) -> None:
    """Collect every number in a tool result, including numbers inside strings."""
    if isinstance(obj, bool) or obj is None:
        return
    if isinstance(obj, (int, float)):
        if obj == obj:  # not NaN
            out.append(float(obj))
    elif isinstance(obj, str):
        for tok in re.findall(r"\d[\d,]*(?:\.\d+)?", obj):
            try:
                out.append(float(tok.replace(",", "")))
            except ValueError:
                pass
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k == "verification":
                continue
            _flatten_numbers(v, out)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            _flatten_numbers(v, out)


def _parse_token(tok: str) -> tuple[float, float, bool] | None:
    """Return (value, rounding_half_unit, had_suffix_or_percent) or None.

    rounding_half_unit is half of the last digit shown, in the figure's own units:
    '$36.0k' -> 50, '52.3%' -> 0.05, '1,235' -> 0.5."""
    t = tok.strip().replace("−", "-").replace("$", "").replace("€", "")
    scale, pct = 1.0, False
    if t.endswith("%"):
        pct, t = True, t[:-1].strip()
    elif t and t[-1].lower() in _SUFFIX:
        scale, t = _SUFFIX[t[-1].lower()], t[:-1].strip()
    t = t.replace(",", "")
    try:
        val = float(t)
    except ValueError:
        return None
    decimals = len(t.split(".")[1]) if "." in t else 0
    return val * scale, 0.5 * 10 ** (-decimals) * scale, scale != 1.0 or pct


def _matches(value: float, half_unit: float, scaled: bool, pool: list[float]) -> bool:
    # Rounding tolerance: half a unit of the last digit shown ("$36.0k" allows +/-50).
    tol = half_unit + 1e-9
    return any(abs(value - p) <= tol for p in pool)


def _derived_pool(base: list[float], include_ratios: bool = False) -> list[float]:
    """Simple derivations a model may legitimately make: differences and sums (a-b, a+b).
    Ratios and percent changes (a/b*100, (a-b)/b*100) are opt-in via include_ratios.

    Built from the first _MAX_POOL distinct values of ONE tool call, in the order the
    tool returned them (headline fields come first). Mixing all calls would make the
    pool so dense that almost any invented number would match.
    """
    seen, ordered = set(), []
    for v in base:
        if v not in seen:
            seen.add(v)
            ordered.append(v)
    base = ordered[:_MAX_POOL]
    derived: list[float] = []
    for a, b in itertools.permutations(base, 2):
        derived.append(a - b)
        if a >= b:
            derived.append(a + b)
        if include_ratios and b:
            derived.append(a / b * 100)
            derived.append((a - b) / b * 100)
            derived.append(a / b)
    return derived


def extract_answer_numbers(answer: str) -> list[str]:
    """Numbers worth checking: ignores dates, and small bare integers (counts, ordinals)."""
    text = _DATE_RE.sub(" ", answer)
    found = []
    for m in _NUM_RE.finditer(text):
        tok = m.group(0).strip()
        parsed = _parse_token(tok)
        if parsed is None:
            continue
        val, half, scaled = parsed
        has_marker = scaled or "$" in tok or "€" in tok or "%" in tok
        is_bare_int = not has_marker and "." not in tok
        if is_bare_int and abs(val) <= 10:
            continue  # "top 3", "5 stores"
        if is_bare_int and 1900 <= val <= 2100:
            continue  # a bare year
        found.append(tok)
    return found


def check_numbers_traceable(answer: str, tool_calls: list[dict], derived: str = "none") -> dict:
    """Check that figures in `answer` trace back to tool results.

    `derived` controls which self-computed figures are accepted:
      "none"    - only figures that appear in tool output (strictest, default)
      "amounts" - also differences and sums of two figures from the same tool call
      "all"     - also ratios and percent changes (measured to be too permissive, see docs/evals.md)

    Returns:
        {
          "checked": int,                 # figures examined
          "unverified": [str, ...],       # figures with no match in tool output
          "no_tool_called": bool,         # answer has figures but no tool ran
          "ok": bool,
        }
    """
    tokens = extract_answer_numbers(answer or "")
    if not tokens:
        return {"checked": 0, "unverified": [], "no_tool_called": False, "ok": True}

    base: list[float] = []
    per_call: list[list[float]] = []
    for tc in tool_calls or []:
        res = tc.get("result")
        if isinstance(res, dict) and "error" in res and len(res) == 1:
            continue  # an error result has no figures to cite
        one: list[float] = []
        _flatten_numbers(res, one)
        _flatten_numbers(tc.get("input"), one)  # e.g. "top 5", threshold 2.0
        per_call.append(one)
        base.extend(one)
    if not tool_calls:
        return {"checked": len(tokens), "unverified": tokens,
                "no_tool_called": True, "ok": False}

    pool = list(base)
    derived_pool = None  # computed lazily, only if something fails the direct match
    unverified = []
    for tok in tokens:
        val, half, scaled = _parse_token(tok)
        candidates = {val, abs(val)}
        if _matches(val, half, scaled, pool) or \
           (val < 0 and _matches(abs(val), half, scaled, pool)):
            continue
        if derived == "none":
            unverified.append(tok)
            continue
        if derived_pool is None:
            derived_pool = [d for one in per_call
                            for d in _derived_pool(one, include_ratios=(derived == "all"))]
        if any(_matches(c, half, scaled, derived_pool) for c in candidates):
            continue
        unverified.append(tok)
    return {"checked": len(tokens), "unverified": unverified,
            "no_tool_called": False, "ok": not unverified}
