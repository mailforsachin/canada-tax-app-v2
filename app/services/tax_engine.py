from sqlalchemy import text
from sqlalchemy.orm import Session


def _sum_scalar(db: Session, sql: str, params: dict) -> float:
    """
    Helper to safely return a float from SUM() queries.
    """
    result = db.execute(text(sql), params).scalar()
    return float(result or 0.0)


def run_tax_from_uploads(db: Session, user_id: int, tax_year: int) -> dict:
    """
    Core tax engine for V2.

    Aggregates:
      - Employment income
      - Rental net income
      - Allowable expenses
      - Other CRA deductions

    Returns a flat JSON object consumed by summary UI.
    """

    # --- Employment income ---
    employment_income_total = _sum_scalar(
        db,
        """
        SELECT SUM(gross_pay)
        FROM employment_income
        WHERE user_id = :uid
          AND tax_year = :ty
        """,
        {"uid": user_id, "ty": tax_year},
    )

    income_tax_withheld_total = _sum_scalar(
        db,
        """
        SELECT SUM(income_tax_withheld)
        FROM employment_income
        WHERE user_id = :uid
          AND tax_year = :ty
        """,
        {"uid": user_id, "ty": tax_year},
    )

    cpp_withheld_total = _sum_scalar(
        db,
        """
        SELECT SUM(cpp_withheld)
        FROM employment_income
        WHERE user_id = :uid
          AND tax_year = :ty
        """,
        {"uid": user_id, "ty": tax_year},
    )

    ei_withheld_total = _sum_scalar(
        db,
        """
        SELECT SUM(ei_withheld)
        FROM employment_income
        WHERE user_id = :uid
          AND tax_year = :ty
        """,
        {"uid": user_id, "ty": tax_year},
    )

    # --- Rental income (handle legacy NULL tax_year rows) ---
    rental_net_income_total = _sum_scalar(
        db,
        """
        SELECT SUM(net_received)
        FROM rental_income
        WHERE user_id = :uid
          AND (tax_year = :ty OR tax_year IS NULL)
        """,
        {"uid": user_id, "ty": tax_year},
    )

    # --- Expenses (handle legacy 'year' column) ---
    expenses_total = _sum_scalar(
        db,
        """
        SELECT SUM(
            amount
            * (business_use_percent / 100)
            * (owner_share_percent / 100)
        )
        FROM expenses
        WHERE user_id = :uid
          AND (tax_year = :ty OR year = :ty)
        """,
        {"uid": user_id, "ty": tax_year},
    )

    # --- Other CRA items ---
    other_cra_deductions_total = _sum_scalar(
        db,
        """
        SELECT SUM(amount)
        FROM other_cra_items
        WHERE user_id = :uid
          AND tax_year = :ty
        """,
        {"uid": user_id, "ty": tax_year},
    )

    # --- Taxable income ---
    taxable_income = (
        employment_income_total
        + rental_net_income_total
        - expenses_total
        - other_cra_deductions_total
    )

    # --- Placeholder tax math (can evolve later) ---
    federal_tax = max(taxable_income * 0.1875, 0.0)
    provincial_tax = 0.0
    total_tax = federal_tax + provincial_tax

    return {
        "user_id": user_id,
        "tax_year": tax_year,

        "employment_income_total": round(employment_income_total, 2),
        "rental_net_income_total": round(rental_net_income_total, 2),
        "expenses_total": round(expenses_total, 2),
        "other_cra_deductions_total": round(other_cra_deductions_total, 2),

        "taxable_income": round(taxable_income, 2),

        "income_tax_withheld_total": round(income_tax_withheld_total, 2),
        "cpp_withheld_total": round(cpp_withheld_total, 2),
        "ei_withheld_total": round(ei_withheld_total, 2),

        "federal_tax": round(federal_tax, 2),
        "provincial_tax": round(provincial_tax, 2),
        "total_tax": round(total_tax, 2),
    }
