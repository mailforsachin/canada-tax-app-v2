from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from app.dependencies import get_current_user_optional
from app.services.year_summary import get_year_summary, NoCalculationFound

templates = Jinja2Templates(directory="app/templates")

router = APIRouter()


@router.get("/app/summary")
def summary_page(
    request: Request,
    tax_year: int = Query(2024, ge=2000),
    current_user: Optional[Any] = Depends(get_current_user_optional),
):
    """
    Render the HTML tax summary page for the logged-in user.
    Reuses the same year-summary engine we just wired.
    """
    # if not logged in, redirect to login
    if current_user is None:
        return RedirectResponse("/login", status_code=303)

    user_id = current_user.id

    aggregates: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

    try:
        summary = get_year_summary(user_id=user_id, tax_year=tax_year)
        aggregates = summary.aggregates
    except NoCalculationFound:
        error = "No calculation found for this year. Please upload your CSVs and run the tax engine."
    except Exception as exc:
        error = f"Failed to build year summary: {exc}"

    return templates.TemplateResponse(
        "summary.html",
        {
            "request": request,
            "user": current_user,
            "tax_year": tax_year,
            "aggregates": aggregates,
            "error": error,
        },
    )
