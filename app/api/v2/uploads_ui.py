from fastapi import APIRouter, Depends, File, UploadFile, HTTPException
from typing import Any
import logging

log = logging.getLogger(__name__)
router = APIRouter()

# Robust import of get_current_user
try:
    from app.core.auth import get_current_user  # type: ignore
except Exception:
    try:
        from app.auth import get_current_user  # type: ignore
    except Exception:
        def get_current_user():
            raise RuntimeError("get_current_user dependency not found. Please provide auth dependency.")

# Placeholder: you probably have CSV processing functions; try to import them, otherwise stub.
try:
    from app.services.uploads import process_uploaded_csv  # type: ignore
except Exception:
    def process_uploaded_csv(user_id: int, tax_year: int, upload_type: str, upload_file):
        raise RuntimeError("process_uploaded_csv not found. Please provide implementation in app.services.uploads")

# Generic upload handler for CSVs (employment, rental, expenses, other-cra-items)
@router.post("/api/v2/uploads/{upload_type}?tax_year={{ tax_year }}")
async def upload_csv(upload_type: str, tax_year: int, file: UploadFile = File(...), current_user: Any = Depends(get_current_user)):
    # derive user_id from authenticated session
    user_id = getattr(current_user, "id", None) or (current_user.get("id") if isinstance(current_user, dict) else None)
    if not user_id:
        log.error("upload_csv called but current_user has no id: %r", current_user)
        raise HTTPException(status_code=401, detail="Authenticated user not found")
    log.info("upload_csv called by user_id=%s upload_type=%s tax_year=%s filename=%s", user_id, upload_type, tax_year, getattr(file, "filename", None))
    # delegate to your CSV processing function (implementations may vary)
    return process_uploaded_csv(user_id=user_id, tax_year=tax_year, upload_type=upload_type, upload_file=file)
