from fastapi import APIRouter

from app.api.v2.tax_from_uploads import router as tax_from_uploads_router
from app.api.v2.auth_me import router as auth_me_router
from app.api.v2.uploads import router as uploads_router
from app.api.v2.tax_summary import router as tax_summary_router

# All v2 APIs are under /api/v2
api_v2_router = APIRouter(prefix="/api/v2")

# Tax summary (legacy year-summary)
api_v2_router.include_router(tax_summary_router, tags=["tax"])

# Upload endpoints (/api/v2/uploads/...)
api_v2_router.include_router(uploads_router, tags=["uploads"])

# Run-from-uploads (/api/v2/tax/run-from-uploads)
api_v2_router.include_router(tax_from_uploads_router, tags=["tax-from-uploads"])

# Auth "who am I" endpoint (/api/v2/auth/me)
api_v2_router.include_router(auth_me_router, tags=["auth"])
