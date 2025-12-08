from typing import Dict
from sqlalchemy.orm import Session
from sqlalchemy import text


def _compute_bracket_tax(income: float, brackets) -> float:
    """
    Simple bracket calculator for preview purposes.
    """
    remaining = max(income, 0.0)
    tax = 0.0
    last_limit = 0.0

    for limit, rate in brackets:
        if remaining <= 0:
            break
        band_income = min(remaining, limit - last_limit)
        if band_income > 0:
            tax += band_income * rate
            remaining -= band_income
        last_limit = limit

    if remaining > 0 and brackets:
        _, last_rate = brackets[-1]
        tax += remaining * last_rate

    return tax


def _federal_brackets_2025():
    return [
        (53359, 0.15),
        (106717, 0.205),
        (165430, 0.26),
        (235675, 0.29),
    ]


def _alberta_brackets_2025():
    return [
        (148269, 0.10),
        (177922, 0.12),
        (237230, 0.13),
        (355845, 0.14),
    ]


def compute_aggregates_from_uploads(
    db: Session,
    *,
    user_id: int,
    tax_year: int,
) -> Dict:
    """
    Aggregate employment + rental + property expenses for a user/year
    using raw SQL on:

      - employment_income (gross_pay, income_tax_withheld, start_date)
      - rental_income (net_received, start_date)
      - expenses (amount, year, property_id)
    """

    params = {"uid": user_id, "year": tax_year}

    # Employment income total
    emp_income_sql = text(
        """
        SELECT COALESCE(SUM(gross_pay), 0) AS total
        FROM employment_income
        WHERE user_id = :uid
          AND YEAR(start_date) = :year
        """
    )
    employment_income_total = float(db.execute(emp_income_sql, params).scalar() or 0.0)

    # Employment tax deducted total
    emp_tax_sql = text(
        """
        SELECT COALESCE(SUM(income_tax_withheld), 0) AS total
        FROM employment_income
        WHERE user_id = :uid
          AND YEAR(start_date) = :year
        """
    )
    employment_tax_deducted_total = float(db.execute(emp_tax_sql, params).scalar() or 0.0)

    # Rental gross: treat net_received as gross for preview
    rental_gross_sql = text(
        """
        SELECT COALESCE(SUM(net_received), 0) AS total
        FROM rental_income
        WHERE user_id = :uid
          AND YEAR(start_date) = :year
        """
    )
    rental_gross_total = float(db.execute(rental_gross_sql, params).scalar() or 0.0)

    # Rental property expenses: any expense with property_id and matching year
    rental_expenses_sql = text(
        """
        SELECT COALESCE(SUM(amount), 0) AS total
        FROM expenses
        WHERE user_id = :uid
          AND property_id IS NOT NULL
          AND year = :year
        """
    )
    rental_expenses_total = float(db.execute(rental_expenses_sql, params).scalar() or 0.0)

    rental_net_total = rental_gross_total - rental_expenses_total
    if rental_net_total < 0:
        rental_net_total = 0.0

    taxable_income = employment_income_total + rental_net_total
    if taxable_income < 0:
        taxable_income = 0.0

    fed_tax = _compute_bracket_tax(taxable_income, _federal_brackets_2025())
    prov_tax = _compute_bracket_tax(taxable_income, _alberta_brackets_2025())
    total_tax = fed_tax + prov_tax

    return {
        "employment_income_total": employment_income_total,
        "employment_tax_deducted_total": employment_tax_deducted_total,
        "rental_gross_total": rental_gross_total,
        "rental_expenses_total": rental_expenses_total,
        "rental_net_total": rental_net_total,
        "taxable_income": taxable_income,
        "federal_tax_estimate": fed_tax,
        "provincial_tax_estimate": prov_tax,
        "total_tax_estimate": total_tax,
    }


def run_tax_from_uploads(
    db: Session,
    *,
    user_id: int,
    tax_year: int,
) -> Dict:
    """
    Service entry point used by the API endpoint.
    """
    agg = compute_aggregates_from_uploads(db, user_id=user_id, tax_year=tax_year)
    return {
        "user_id": user_id,
        "tax_year": tax_year,
        "aggregates": agg,
    }
