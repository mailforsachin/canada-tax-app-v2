# services package exports
from . import upload_service
from . import year_summary

# convenience re-exports
try:
    handle_employment_upload = upload_service.handle_employment_upload
    handle_rental_upload = upload_service.handle_rental_upload
    handle_expenses_upload = upload_service.handle_expenses_upload
    handle_other_cra_upload = upload_service.handle_other_cra_upload
except Exception:
    pass

__all__ = ["upload_service", "year_summary", "handle_employment_upload", "handle_rental_upload", "handle_expenses_upload", "handle_other_cra_upload"]
