# compatibility/debug endpoint: expose exact path /api/v2/tax/year-summary
from fastapi import APIRouter, Request, Query, HTTPException
from typing import Any, Dict
import logging
# read the original helpers to call the service
from app.api.v2 import tax_year_summary_api as ty

logger = logging.getLogger("year_summary_compat_debug")
router = APIRouter()

@router.get("/tax/year-summary", summary="Compatibility: tax year summary (proxy, debug)")
def compat_year_summary(
    tax_year: int = Query(..., description="Tax year, e.g. 2025"),
    request: Request = None,
) -> Dict[str, Any]:
    # -- debug: log session + cookies + headers so we can see why auth fails --
    try:
        session = getattr(request, "session", None)
        logger.info("compat_year_summary: request.cookies_keys=%s cookies=%r",
                    list(request.cookies.keys()), dict(request.cookies))
        # log the raw incoming cookie header if available
        raw_cookie = request.headers.get("cookie")
        logger.info("compat_year_summary: raw cookie header=%r", raw_cookie)
        logger.info("compat_year_summary: request.session=%r", session)
    except Exception as e:
        logger.exception("compat_year_summary: failed to read session/cookies: %s", e)

    if not session:
        raise HTTPException(status_code=401, detail="Not authenticated")

    user_id = session.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Not authenticated")

    try:
        summary = ty._call_year_summary_service(user_id=int(user_id), tax_year=tax_year)
        normalized = ty._normalize_summary(summary)
        if normalized is None:
            return {"ok": True, "user_id": int(user_id), "tax_year": tax_year, "summary": None}
        return normalized
    except Exception as e:
        logger.exception("compat_year_summary: service call failed")
        raise HTTPException(status_code=500, detail=f"Compatibility proxy failed: {str(e)}")
