from fastapi import APIRouter, Depends
from app.core.auth import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/me")
def read_me(current_user = Depends(get_current_user)):
    """
    Simple "who am I" endpoint.

    Right now returns the dummy user from get_current_user(),
    e.g. {"id": 3}. Once you plug real auth, this will reflect
    the real logged-in user.
    """
    return current_user
