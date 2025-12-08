from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.tax_engine import run_tax_from_uploads as engine_run_from_uploads
from app.services.year_summary import save_tax_calculation

router = APIRouter(prefix="/tax", tags=["tax"])


@router.post("/run-from-uploads")
def run_from_uploads(
    request: Request,
    user_id: int,
    tax_year: int,
    db: Session = Depends(get_db),
):
    """
    Run the tax engine based on whatever CSV uploads exist for (user_id, tax_year).

    Behaviour:
      * Always calls the engine and upserts into tax_calculations.
      * If the client prefers JSON (API / Postman / curl), returns JSON.
      * If the client is a browser form (Accept contains text/html),
        redirect back to /app/summary?tax_year=... so you see the pretty page.
    """
    result = engine_run_from_uploads(db=db, user_id=user_id, tax_year=tax_year)

    # Persist the result for year-summary features
    save_tax_calculation(db, user_id=user_id, tax_year=tax_year, result=result)

    accept = (request.headers.get("accept") or "").lower()
    if "text/html" in accept:
        # Came from the web UI – go back to the summary page
        return RedirectResponse(
            url=f"/app/summary?tax_year={tax_year}",
            status_code=303,
        )

    # Default: JSON API
    return JSONResponse(content=result)
