from datetime import datetime

from fastapi import APIRouter, Request, Query
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/app/summary")
def tax_summary_page(
    request: Request,
    user_id: int = Query(2, ge=1),
    tax_year: int = Query(datetime.now().year),
):
    """
    Simple UI that calls /api/v2/tax/run-from-uploads from the browser.

    It does NOT talk to the DB directly; all heavy lifting is done
    by the API you already tested via curl.
    """
    return templates.TemplateResponse(
        "tax_summary.html",
        {
            "request": request,
            "user_id": user_id,
            "tax_year": tax_year,
        },
    )
