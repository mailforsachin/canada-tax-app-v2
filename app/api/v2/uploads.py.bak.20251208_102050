from fastapi import APIRouter, Depends, File, UploadFile, HTTPException
from typing import Any
import logging

log = logging.getLogger(__name__)

# This router will be included in main.py with prefix="/api/v2"
# So the final path will be: /api/v2/uploads/{upload_type}?tax_year=...
router = APIRouter(prefix="/uploads", tags=["uploads"])

# Robust import of get_current_user
try:
    from app.core.auth import get_current_user  # type: ignore
except Exception:
    try:
        from app.auth import get_current_user  # type: ignore
    except Exception:
        def get_current_user():
            raise RuntimeError(
                "get_current_user dependency not found. Please provide auth dependency."
            )

# CSV processing function (you already have this in app.services.uploads)
try:
    from app.services.uploads import process_uploaded_csv  # type: ignore
except Exception:
    def process_uploaded_csv(user_id: int, tax_year: int, upload_type: str, upload_file):
        raise RuntimeError(
            "process_uploaded_csv not found. Please provide implementation in app.services.uploads"
        )


@router.post("/{upload_type}")
async def upload_csv(
    upload_type: str,
    tax_year: int,
    file: UploadFile = File(...),
    current_user: Any = Depends(get_current_user),
):
    """
    Generic CSV upload endpoint.

    Final URL (after main.py prefix): /api/v2/uploads/{upload_type}?tax_year=YYYY

    upload_type:
      - employment
      - rental
      - expenses
      - other-cra-items
    """
    # derive user_id from authenticated session
    user_id = getattr(current_user, "id", None) or (
        current_user.get("id") if isinstance(current_user, dict) else None
    )
    if not user_id:
        log.error(
            "upload_csv called but current_user has no id: %r", current_user
        )
        raise HTTPException(status_code=401, detail="Authenticated user not found")

    log.info(
        "upload_csv called by user_id=%s upload_type=%s tax_year=%s filename=%s",
        user_id,
        upload_type,
        tax_year,
        getattr(file, "filename", None),
    )

    # delegate to your CSV processing function
    return process_uploaded_csv(
        user_id=user_id,
        tax_year=tax_year,
        upload_type=upload_type,
        upload_file=file,
    )
