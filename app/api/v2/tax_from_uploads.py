from typing import Any, Optional
import logging

from fastapi import APIRouter, Depends, HTTPException, Request, Query
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.core.auth import get_current_user, get_current_user_optional
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.db.session import get_db

import app.services.tax_engine as tax_engine_module
import app.services.year_summary as year_summary_module

log = logging.getLogger(__name__)

# Included with prefix="/api/v2" -> final path: /api/v2/tax/run-from-uploads
router = APIRouter(prefix="/tax", tags=["tax"])


def engine_run_from_uploads(db: Session, user_id: int, tax_year: int):
    """
    Call the actual tax engine function that runs tax based on uploads.

    In your project this is app.services.tax_engine.calculate_tax_summary(db, user_id, tax_year).
    """
    if not hasattr(tax_engine_module, "calculate_tax_summary"):
        raise RuntimeError(
            "tax_engine.calculate_tax_summary not found. "
            "Check app.services.tax_engine."
        )
    return tax_engine_module.calculate_tax_summary(
        db=db, user_id=user_id, tax_year=tax_year
    )


def save_tax_result(db: Session, user_id: int, tax_year: int, result: Any):
    """
    Try to call year_summary.save_tax_calculation(db, user_id, tax_year, result)
    if it exists; otherwise, just log and skip.
    """
    fn = getattr(year_summary_module, "save_tax_calculation", None)
    if callable(fn):
        return fn(db=db, user_id=user_id, tax_year=tax_year, result=result)

    log.warning(
        "save_tax_calculation not found in app.services.year_summary; "
        "skipping persistence for user_id=%s tax_year=%s",
        user_id,
        tax_year,
    )
    return None


@router.post("/run-from-uploads")
def run_from_uploads(
    tax_year: int,
    request: Request,
    user_id: Optional[int] = Query(default=None),
    current_user: Optional[dict] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    """
    Supports:
    1) Browser: authenticated session -> current_user is not None
    2) Internal: no session -> must pass ?user_id=#
    """
    # Determine the real calling user
    if current_user is not None:
        effective_user_id = current_user["id"] if isinstance(current_user, dict) else current_user.id
    elif user_id is not None:
        effective_user_id = user_id
    else:
        raise HTTPException(status_code=401, detail="Not authenticated")

    log.info("run-from-uploads called by user_id=%s tax_year=%s", effective_user_id, tax_year)

    # Run engine
    try:
        result = engine_run_from_uploads(db=db, user_id=effective_user_id, tax_year=tax_year)
    except Exception as e:
        log.exception("Error while running tax engine")
        raise HTTPException(500, f"Tax engine error: {e}")

    save_tax_result(db=db, user_id=effective_user_id, tax_year=tax_year, result=result)

    # HTML vs JSON
    accept = (request.headers.get("accept") or "").lower()
    if "text/html" in accept:
        return RedirectResponse(f"/app/summary?tax_year={tax_year}", 303)

    return JSONResponse(content=result)
