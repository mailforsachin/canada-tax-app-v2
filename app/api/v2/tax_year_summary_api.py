import logging
from typing import Dict

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from urllib.error import HTTPError

from app.services.year_summary import get_year_summary

log = logging.getLogger(__name__)

router = APIRouter(prefix="/tax", tags=["tax"])

# 🔒 SINGLE ENGINE CONTEXT
EXECUTION_USER_ID = 1


@router.get("/year-summary")
def year_summary(
    request: Request,
    tax_year: int,
):
    """
    Engine-mode summary:
    - Ignore auth
    - Always read for EXECUTION_USER_ID
    """

    user_id = EXECUTION_USER_ID

    log.info("year_summary ENGINE MODE user_id=%s tax_year=%s", user_id, tax_year)

    try:
        raw = get_year_summary(user_id=user_id, tax_year=tax_year)
    except HTTPError as e:
        log.exception("year_summary HTTPError %s", e)
        raise HTTPException(status_code=e.code, detail=f"Engine HTTP error {e.code}")
    except Exception as e:
        log.exception("year_summary unexpected error %s", e)
        raise HTTPException(status_code=500, detail="Internal error in tax summary")

    return { "aggregates" : raw }


@router.get("/year-summary/download")
def year_summary_download(
    request: Request,
    tax_year: int,
):
    """
    Engine-mode summary download (JSON for now)
    """

    user_id = EXECUTION_USER_ID

    log.info(
        "year_summary_download ENGINE MODE user_id=%s tax_year=%s",
        user_id,
        tax_year,
    )

    try:
        raw = get_year_summary(user_id=user_id, tax_year=tax_year)
    except HTTPError as e:
        log.exception("year_summary_download HTTPError %s", e)
        raise HTTPException(status_code=e.code, detail=f"Engine HTTP error {e.code}")
    except Exception as e:
        log.exception("year_summary_download unexpected error %s", e)
        raise HTTPException(status_code=500, detail="Internal error in tax summary export")

    return JSONResponse(content=raw)
