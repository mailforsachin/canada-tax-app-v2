from fastapi import APIRouter, File, UploadFile, HTTPException
from typing import Any
import logging

log = logging.getLogger(__name__)

# This router will be included in main.py with prefix="/api/v2"
# Final path: /api/v2/uploads/{upload_type}?tax_year=YYYY
router = APIRouter(prefix="/uploads", tags=["uploads"])

# CSV processing function
try:
    from app.services.uploads import process_uploaded_csv  # type: ignore
except Exception:
    def process_uploaded_csv(user_id: int, tax_year: int, upload_type: str, upload_file):
        raise RuntimeError(
            "process_uploaded_csv not found. Please provide implementation in app.services.uploads"
        )

# 🔒 SINGLE EXECUTION CONTEXT (NO AUTH)
EXECUTION_USER_ID = 1


@router.post("/{upload_type}")
async def upload_csv(
    upload_type: str,
    tax_year: int,
    file: UploadFile = File(...),
):
    """
    Generic CSV upload endpoint (ENGINE MODE).

    Final URL: /api/v2/uploads/{upload_type}?tax_year=YYYY

    upload_type:
      - employment
      - rental
      - expenses
      - other-cra-items
    """

    user_id = EXECUTION_USER_ID

    log.info(
        "upload_csv ENGINE MODE user_id=%s upload_type=%s tax_year=%s filename=%s",
        user_id,
        upload_type,
        tax_year,
        getattr(file, "filename", None),
    )

    return process_uploaded_csv(
        user_id=user_id,
        tax_year=tax_year,
        upload_type=upload_type,
        upload_file=file,
    )
