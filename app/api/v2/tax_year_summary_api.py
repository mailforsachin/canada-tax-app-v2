import logging
from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from urllib.error import HTTPError

from app.core.auth import get_current_user
from app.services.year_summary import get_year_summary

log = logging.getLogger(__name__)

# IMPORTANT: only "/tax" here. App-level prefix "/api/v2" stays in main.py
router = APIRouter(prefix="/tax", tags=["tax"])


@router.get("/year-summary")
def year_summary(
    request: Request,
    tax_year: int,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    user_id = current_user.get("id")
    if not user_id:
        log.warning("year_summary: no user_id on current_user=%r", current_user)
        raise HTTPException(status_code=401, detail="Not authenticated")

    log.info("year_summary: user_id=%s tax_year=%s", user_id, tax_year)

    try:
        raw = get_year_summary(user_id=user_id, tax_year=tax_year)
    except HTTPError as e:
        log.exception("year_summary: engine HTTPError %s", e)
        raise HTTPException(status_code=e.code, detail=f"Engine HTTP error {e.code}")
    except Exception as e:
        log.exception("year_summary: unexpected error %s", e)
        raise HTTPException(status_code=500, detail="Internal error in tax summary")

    return raw


@router.get("/year-summary/download")
def year_summary_download(
    request: Request,
    tax_year: int,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """
    For now, reuse get_year_summary and return JSON.
    We can later switch this to file download if needed.
    """
    user_id = current_user.get("id")
    if not user_id:
        log.warning(
            "year_summary_download: no user_id on current_user=%r", current_user
        )
        raise HTTPException(status_code=401, detail="Not authenticated")

    log.info("year_summary_download: user_id=%s tax_year=%s", user_id, tax_year)

    try:
        raw = get_year_summary(user_id=user_id, tax_year=tax_year)
    except HTTPError as e:
        log.exception("year_summary_download: engine HTTPError %s", e)
        raise HTTPException(status_code=e.code, detail=f"Engine HTTP error {e.code}")
    except Exception as e:
        log.exception("year_summary_download: unexpected error %s", e)
        raise HTTPException(status_code=500, detail="Internal error in tax summary export")

    return JSONResponse(content=raw)
