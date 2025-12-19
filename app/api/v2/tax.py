from fastapi import APIRouter, Depends, Request, HTTPException
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy.orm import Session
import logging

from app.db.session import get_db
from app.services.tax_engine import run_tax_from_uploads
from app.services.year_summary import save_tax_calculation

log = logging.getLogger(__name__)

router = APIRouter(prefix="/tax", tags=["tax"])

# 🔒 SINGLE ENGINE CONTEXT (MVP MODE)
EXECUTION_USER_ID = 1


@router.post("/run-from-uploads")
def run_from_uploads(
    request: Request,
    tax_year: int,
    db: Session = Depends(get_db),
):
    """
    Run tax calculation from uploaded CSV data.

    MVP rules:
    - Ignore auth
    - Ignore user_id from request
    - Always execute for EXECUTION_USER_ID
    """

    user_id = EXECUTION_USER_ID
    log.info("Running tax engine for user_id=%s tax_year=%s", user_id, tax_year)

    try:
        result = run_tax_from_uploads(
            db=db,
            user_id=user_id,
            tax_year=tax_year,
        )
    except Exception as e:
        log.exception("Tax engine execution failed")
        raise HTTPException(
            status_code=500,
            detail=f"Tax engine error: {str(e)}",
        )

    # Persist snapshot (non-fatal if it fails)
    try:
        save_tax_calculation(
            db=db,
            user_id=user_id,
            tax_year=tax_year,
            result=result,
        )
    except Exception:
        log.warning("save_tax_calculation failed; continuing without persistence")

    accept = (request.headers.get("accept") or "").lower()

    # Browser → redirect back to summary
    if "text/html" in accept:
        return RedirectResponse(
            url=f"/app/summary?tax_year={tax_year}",
            status_code=303,
        )

    # API / fetch → JSON
    return JSONResponse(content=result)
