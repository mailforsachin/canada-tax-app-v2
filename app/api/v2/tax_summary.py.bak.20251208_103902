from fastapi import APIRouter, HTTPException

from app.services.year_summary import (
    YearSummary,
    NoCalculationFound,
    get_year_summary,
)


router = APIRouter()


@router.get("/year-summary")
def year_summary(user_id: int, tax_year: int):
    """
    JSON summary for a given user/year.

    Example:
      /api/v2/tax/year-summary?user_id=2&tax_year=2025
    """
    try:
        ys: YearSummary = get_year_summary(user_id=user_id, tax_year=tax_year)
    except NoCalculationFound as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:  # defensive
        raise HTTPException(status_code=500, detail=str(exc))

    return {
        "user_id": ys.user_id,
        "tax_year": ys.tax_year,
        "aggregates": ys.aggregates,
    }
