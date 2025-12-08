import json
from typing import Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import text

# ---- Simplified 2024-ish brackets (can tune later) ----
FEDERAL_BRACKETS = [
    (0,      0.15),
    (55867,  0.205),
    (111733, 0.26),
    (173205, 0.29),
    (246752, 0.33),
]

ALBERTA_BRACKETS = [
    (0,      0.10),
    (142292, 0.12),
    (170751, 0.13),
    (227668, 0.14),
    (341502, 0.15),
]


def _bracket_tax(income: float, brackets) -> float:
    """Simple marginal tax calculator."""
    if income <= 0:
        return 0.0

    tax = 0.0
    last = 0.0

    for i, (threshold, rate) in enumerate(brackets):
        if income <= threshold:
            tax += max(0.0, income - last) * rate
            return tax
        if i == 0:
            tax += max(0.0, min(income, threshold) - 0.0) * rate
        else:
            tax += max(0.0, threshold - last) * rate
        last = threshold

    # Above last threshold
    final_rate = brackets[-1][1]
    tax += max(0.0, income - last) * final_rate
    return tax


def _sum_scalar(db: Session, sql: str, params: Dict[str, Any]) -> float:
    """Run a SQL and return the first column as float (or 0)."""
    row = db.execute(text(sql), params).fetchone()
    if not row:
        return 0.0
    val = list(row)[0]
    return float(val or 0.0)


def _get_components(db: Session, user_id: int, tax_year: int) -> Dict[str, Any]:
    employment_income = _sum_scalar(
        db,
        """
        SELECT SUM(gross_pay)
        FROM employment_income
        WHERE user_id = :uid
          AND YEAR(start_date) = :ty
        """,
        {"uid": user_id, "ty": tax_year},
    )

    rental_income_net = _sum_scalar(
        db,
        """
        SELECT SUM(net_received)
        FROM rental_income
        WHERE user_id = :uid
          AND YEAR(start_date) = :ty
        """,
        {"uid": user_id, "ty": tax_year},
    )

    business_income = _sum_scalar(
        db,
        """
        SELECT SUM(amount)
        FROM business_income
        WHERE user_id = :uid
          AND YEAR(date) = :ty
        """,
        {"uid": user_id, "ty": tax_year},
    )

    rrsp_contributions = _sum_scalar(
        db,
        """
        SELECT SUM(amount)
        FROM rrsp_contributions
        WHERE user_id = :uid
          AND tax_year = :ty
        """,
        {"uid": user_id, "ty": tax_year},
    )

    tfsa_contributions = _sum_scalar(
        db,
        """
        SELECT SUM(amount)
        FROM tfsa_contributions
        WHERE user_id = :uid
          AND tax_year = :ty
        """,
        {"uid": user_id, "ty": tax_year},
    )

    eligible_credits_estimate = _sum_scalar(
        db,
        """
        SELECT SUM(amount_estimate)
        FROM credit_claims
        WHERE user_id = :uid
          AND tax_year = :ty
          AND eligible = 1
        """,
        {"uid": user_id, "ty": tax_year},
    )

    return {
        "employment_income": employment_income,
        "rental_income_net": rental_income_net,
        "business_income": business_income,
        "rrsp_contributions": rrsp_contributions,
        "tfsa_contributions": tfsa_contributions,
        "eligible_credits_estimate": eligible_credits_estimate,
    }


def _get_property_breakdown(db: Session, user_id: int, tax_year: int):
    """
    Per-property breakdown using:
      - properties
      - rental_income (net_received)
      - expenses (amount)
    """
    rows = db.execute(
        text(
            """
            SELECT
              p.id AS property_id,
              p.name AS property_name,
              (
                SELECT COALESCE(SUM(r.net_received), 0)
                FROM rental_income r
                WHERE r.property_id = p.id
                  AND r.user_id = :uid
                  AND YEAR(r.start_date) = :ty
              ) AS rental_net,
              (
                SELECT COALESCE(SUM(e.amount), 0)
                FROM expenses e
                WHERE e.property_id = p.id
                  AND e.user_id = :uid
                  AND e.year = :ty
              ) AS expenses_total
            FROM properties p
            WHERE p.user_id = :uid
            ORDER BY p.id
            """
        ),
        {"uid": user_id, "ty": tax_year},
    ).fetchall()

    out = []
    for row in rows:
        rental_net = float(row.rental_net or 0.0)
        expenses_total = float(row.expenses_total or 0.0)
        net_after_expenses = rental_net - expenses_total
        out.append(
            {
                "property_id": row.property_id,
                "property_name": row.property_name,
                "rental_net": round(rental_net, 2),
                "expenses_total": round(expenses_total, 2),
                "net_after_expenses": round(net_after_expenses, 2),
            }
        )
    return out


def calculate_tax_summary(db: Session, user_id: int, tax_year: int) -> Dict[str, Any]:
    """
    Main engine used by /api/v2/tax/summary.

    Steps:
      1) Aggregate employment, rental, business, RRSP, TFSA, credits
      2) Compute CRA-style bracket tax (federal + AB)
      3) Build property breakdown
      4) Log JSON snapshot into tax_calculations
    """
    components = _get_components(db, user_id, tax_year)

    employment_income = components["employment_income"]
    rental_income_net = components["rental_income_net"]
    business_income = components["business_income"]
    rrsp_contributions = components["rrsp_contributions"]
    tfsa_contributions = components["tfsa_contributions"]
    eligible_credits_estimate = components["eligible_credits_estimate"]

    gross_income = (employment_income or 0.0) + (rental_income_net or 0.0) + (business_income or 0.0)

    # Taxable income (for now): gross - RRSP
    taxable_before_credits = max(0.0, gross_income - (rrsp_contributions or 0.0))

    fed_raw = _bracket_tax(taxable_before_credits, FEDERAL_BRACKETS)
    ab_raw = _bracket_tax(taxable_before_credits, ALBERTA_BRACKETS)

    total_before_credits = fed_raw + ab_raw
    total_after_credits = max(0.0, total_before_credits - (eligible_credits_estimate or 0.0))

    # Adjust fed/AB proportionally so they sum to the credit-adjusted total
    if total_before_credits > 0:
        ratio = total_after_credits / total_before_credits
        federal_tax = fed_raw * ratio
        provincial_tax = ab_raw * ratio
    else:
        federal_tax = 0.0
        provincial_tax = 0.0

    net_income = taxable_before_credits  # rough for now

    property_breakdown = _get_property_breakdown(db, user_id, tax_year)

    result = {
        "user_id": user_id,
        "tax_year": tax_year,
        "components": {
            # Keep same keys / string formats as old engine
            "employment_income": f"{employment_income:.1f}" if employment_income is not None else "0.0",
            "rental_income_net": f"{rental_income_net:.1f}" if rental_income_net is not None else "0.0",
            "business_income": f"{business_income:.2f}",
            "rrsp_contributions": f"{rrsp_contributions:.1f}",
            "tfsa_contributions": f"{tfsa_contributions:.1f}",
            "eligible_credits_estimate": f"{eligible_credits_estimate:.2f}",
        },
        "summary": {
            "gross_income": f"{gross_income:.2f}",
            "net_income": f"{net_income:.2f}",
            "taxable_income": f"{taxable_before_credits:.2f}",
            "federal_tax_estimate": f"{federal_tax:.4f}",
            "provincial_tax_estimate": f"{provincial_tax:.4f}",
            "total_tax_estimate": f"{total_after_credits:.4f}",
        },
        "property_breakdown": property_breakdown,
    }

    # Persist snapshot, but don't break API if insert fails
    try:
        db.execute(
            text(
                """
                INSERT INTO tax_calculations (user_id, tax_year, result_json)
                VALUES (:uid, :ty, :payload)
                """
            ),
            {
                "uid": user_id,
                "ty": tax_year,
                "payload": json.dumps(result),
            },
        )
        db.commit()
    except Exception:
        db.rollback()

    return result
