"""
CRA line metadata + helper to build a CRA-style summary
from the existing tax engine result dict.

This file is *read-only* for now – no existing code calls it yet.
Later steps will import and use this to drive UI & reports.
"""

from typing import Any, Dict, List


# Core mapping of our internal keys -> CRA lines / labels.
# We will extend this over time as we wire more pieces in.
CRA_LINES: Dict[str, Dict[str, Any]] = {
    # Income
    "employment_income": {
        "line": 10100,
        "code": "10100",
        "label": "Employment income (T4 box 14)",
        "section": "Income",
    },
    "rental_net_income": {
        # Strictly, T1 uses line 12600 for rental income via T776.
        "line": 12600,
        "code": "12600",
        "label": "Net rental income (T776 → line 12600)",
        "section": "Income",
    },
    "business_net_income": {
        # Self-employment income lines 13xxx (T2125 etc.) – we keep it generic here.
        "line": 13500,
        "code": "13500",
        "label": "Net self-employment income (T2125 series)",
        "section": "Income",
    },

    # High-level totals
    "total_income": {
        "line": 15000,
        "code": "15000",
        "label": "Total income",
        "section": "Totals",
    },
    "net_income": {
        "line": 23600,
        "code": "23600",
        "label": "Net income",
        "section": "Totals",
    },
    "taxable_income": {
        "line": 26000,
        "code": "26000",
        "label": "Taxable income",
        "section": "Totals",
    },

    # Tax calculations
    "federal_tax": {
        "line": 42000,
        "code": "42000",
        "label": "Net federal tax",
        "section": "Tax",
    },
    "provincial_tax": {
        "line": 42800,
        "code": "42800",
        "label": "Provincial / territorial tax",
        "section": "Tax",
    },
    "total_payable": {
        "line": 43500,
        "code": "43500",
        "label": "Total payable",
        "section": "Tax",
    },

    # Withholding and final result
    "tax_withheld": {
        "line": 43700,
        "code": "43700",
        "label": "Total income tax deducted (all slips)",
        "section": "Payments & credits",
    },
    "net_refund_or_balance": {
        "line": 44000,
        "code": "44000",
        "label": "Refund / balance owing (44000 / 44800 / 44900)",
        "section": "Payments & credits",
    },

    # Contributions (non-refundable credit inputs)
    "cpp_contributions": {
        "line": 31200,
        "code": "31200",
        "label": "CPP contributions (employee, T4 box 16/17)",
        "section": "Credits",
    },
    "ei_premiums": {
        "line": 31220,
        "code": "31220",
        "label": "EI premiums (T4 box 18/24)",
        "section": "Credits",
    },
    # Enhanced CPP could be added as 31260 if/when we separate it.
}


def build_cra_summary(base_result: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Given the existing tax engine result dict (whatever keys it has),
    build a list of CRA-style lines with:

      - code (string, e.g. "10100")
      - line (int, e.g. 10100)
      - label (human readable)
      - section ("Income", "Totals", "Tax", "Credits", "Payments & credits")
      - amount (float / int, from base_result, default 0)
      - source_key (the original key we pulled from, e.g. "employment_income")

    This is *read-only* and safe: if a key doesn't exist in base_result,
    we just use amount = 0 and still include the line (or you can filter
    zeros out later if you prefer).
    """
    rows: List[Dict[str, Any]] = []

    for key, meta in CRA_LINES.items():
        amount = base_result.get(key, 0) if isinstance(base_result, dict) else 0

        rows.append(
            {
                "source_key": key,
                "line": meta["line"],
                "code": meta["code"],
                "label": meta["label"],
                "section": meta["section"],
                "amount": amount,
            }
        )

    # Optionally, you can sort by line number so it's T1-style order.
    rows.sort(key=lambda r: r["line"])
    return rows
