from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict
import urllib.request
import urllib.parse
import json


API_BASE = "http://127.0.0.1:8020"


class NoCalculationFound(Exception):
    """
    Kept for backward compatibility with existing imports.
    Right now we always call the engine; you can raise this later
    if you add 'no data' logic.
    """
    pass


@dataclass
class YearSummary:
    user_id: int
    tax_year: int
    aggregates: Dict[str, Any]


def _call_engine(user_id: int, tax_year: int) -> Dict[str, Any]:
    """
    Call the existing /api/v2/tax/run-from-uploads endpoint on localhost.
    This reuses your existing tax engine logic and avoids touching the DB.
    """
    qs = urllib.parse.urlencode({"user_id": user_id, "tax_year": tax_year})
    url = f"{API_BASE}/api/v2/tax/run-from-uploads?{qs}"

    # POST with empty body
    req = urllib.request.Request(url, data=b"", method="POST")
    with urllib.request.urlopen(req) as resp:
        status = resp.status
        body = resp.read().decode("utf-8", errors="ignore")

    if status != 200:
        raise RuntimeError(f"Engine call failed ({status}): {body}")

    try:
        data = json.loads(body)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Failed to decode engine JSON: {exc} - raw={body!r}") from exc

    if not isinstance(data, dict):
        raise RuntimeError(f"Unexpected engine response type: {type(data)!r}")

    return data


def get_year_summary(user_id: int, tax_year: int) -> YearSummary:
    """
    Return a YearSummary dataclass built directly from the engine output.
    """
    aggregates = _call_engine(user_id, tax_year)
    return YearSummary(user_id=user_id, tax_year=tax_year, aggregates=aggregates)


def year_summary_to_csv(summary: YearSummary) -> str:
    """
    Very simple CSV: key,value
    """
    lines = ["key,value"]
    for key, value in summary.aggregates.items():
        # turn nested structures into JSON strings
        if isinstance(value, (dict, list)):
            value_str = json.dumps(value)
        else:
            value_str = str(value)
        # basic CSV escaping
        value_str = value_str.replace('"', '""')
        lines.append(f'{key},"{value_str}"')
    return "\n".join(lines)
