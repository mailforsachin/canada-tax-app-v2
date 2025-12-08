from typing import Any, Dict
from contextlib import contextmanager

from app.db.session import SessionLocal
from app.services import upload_service


@contextmanager
def get_db_session():
    """Simple context manager around SessionLocal so we always close the DB."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()




def process_uploaded_csv(
    user_id: int,
    tax_year: int,
    upload_type: str,
    upload_file: Any,
) -> Dict[str, Any]:
    """
    Adapter for /api/v2/uploads/{upload_type}?tax_year=YYYY

    - reads bytes from FastAPI UploadFile (or accepts a bytes/file-like),
    - calls upload_service.process_upload with filename + file_bytes,
    - normalizes return shapes (tuple or dict).
    """
    with get_db_session() as db:
        # determine filename and bytes in a way that works for UploadFile or raw bytes
        filename = None
        file_bytes = None

        # FastAPI UploadFile has .filename and .file (a SpooledTemporaryFile)
        try:
            if hasattr(upload_file, "filename"):
                filename = upload_file.filename
            if hasattr(upload_file, "file"):
                # file is file-like; read bytes synchronously
                upload_file.file.seek(0)
                file_bytes = upload_file.file.read()
            elif hasattr(upload_file, "read"):
                # maybe an async UploadFile; attempt read (some adapters call read() synchronously)
                try:
                    file_bytes = upload_file.read()
                except Exception:
                    # cannot read synchronously
                    file_bytes = None
            elif isinstance(upload_file, (bytes, bytearray)):
                file_bytes = bytes(upload_file)
            else:
                # last-resort: str -> bytes
                file_bytes = None
        except Exception as e:
            return {"upload_id": None, "rows_inserted": 0, "user_id": user_id, "tax_year": tax_year, "upload_type": upload_type, "error": f"failed to read upload: {e}"}

        if filename is None:
            # fallback name
            filename = getattr(upload_file, "name", "upload.csv")

        if file_bytes is None:
            return {"upload_id": None, "rows_inserted": 0, "user_id": user_id, "tax_year": tax_year, "upload_type": upload_type, "error": "could not read file bytes"}

        # call the service with the expected keyword names
        res = upload_service.process_upload(
            db=db,
            user_id=user_id,
            tax_year=tax_year,
            upload_type=upload_type,
            filename=filename,
            file_bytes=file_bytes,
        )

    # normalize return values
    upload_id = None
    rows_inserted = 0
    error = None

    if isinstance(res, (list, tuple)) and len(res) >= 2:
        upload_id, rows_inserted = res[0], res[1]
    elif isinstance(res, dict):
        if res.get("ok") is True or res.get("ok") == "True":
            upload_id = res.get("upload_id") or res.get("id")
            rows_inserted = res.get("rows_inserted") or res.get("rows") or 0
        else:
            error = res.get("error") or res.get("msg") or None
            upload_id = upload_id or res.get("upload_id") or res.get("id")
            rows_inserted = rows_inserted or res.get("rows_inserted") or res.get("rows") or 0
    else:
        # try to coerce
        try:
            upload_id = int(res)
        except Exception:
            error = f"unexpected upload service response type: {type(res).__name__}"

    out = {
        "upload_id": upload_id,
        "rows_inserted": rows_inserted,
        "user_id": user_id,
        "tax_year": tax_year,
        "upload_type": upload_type,
    }
    if error:
        out["error"] = str(error)
    return out
