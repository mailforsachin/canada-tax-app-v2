from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict
from sqlalchemy import text
from app.db.session import SessionLocal


class NoCalculationFound(Exception):
    pass


@dataclass
class YearSummary:
    user_id: int
    tax_year: int
    aggregates: Dict[str, Any]


def get_year_summary(user_id: int, tax_year: int) -> Dict[str, Any]:
    """
    Build year summary DIRECTLY from DB.
    This is the source of truth for the dashboard.
    """

    db = SessionLocal()

    try:
        employment_income_total = float(
            db.execute(
                text("""
                    SELECT COALESCE(SUM(gross_pay), 0)
                    FROM employment_income
                    WHERE user_id = :uid AND tax_year = :ty
                """),
                {"uid": user_id, "ty": tax_year},
            ).scalar()
            or 0.0
        )

        income_tax_withheld = float(
            db.execute(
                text("""
                    SELECT COALESCE(SUM(income_tax_withheld), 0)
                    FROM employment_income
                    WHERE user_id = :uid AND tax_year = :ty
                """),
                {"uid": user_id, "ty": tax_year},
            ).scalar()
            or 0.0
        )

        cpp_withheld = float(
            db.execute(
                text("""
                    SELECT COALESCE(SUM(cpp_withheld), 0)
                    FROM employment_income
                    WHERE user_id = :uid AND tax_year = :ty
                """),
                {"uid": user_id, "ty": tax_year},
            ).scalar()
            or 0.0
        )

        ei_withheld = float(
            db.execute(
                text("""
                    SELECT COALESCE(SUM(ei_withheld), 0)
                    FROM employment_income
                    WHERE user_id = :uid AND tax_year = :ty
                """),
                {"uid": user_id, "ty": tax_year},
            ).scalar()
            or 0.0
        )

    finally:
        db.close()

    return {
        "employment_income_total": employment_income_total,
        "income_tax_withheld_total": income_tax_withheld,
        "cpp_withheld_total": cpp_withheld,
        "ei_withheld_total": ei_withheld,
        "taxable_income": employment_income_total,
        "federal_tax": income_tax_withheld,
        "provincial_tax": 0.0,
        "total_tax": income_tax_withheld,
    }
