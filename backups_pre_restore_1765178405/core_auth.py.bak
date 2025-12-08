import logging
from typing import Any, Dict, Optional

from fastapi import HTTPException, Request, status

log = logging.getLogger(__name__)


def _unauthorized(detail: str = "Not authenticated") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
    )


def get_current_user(request: Request) -> Dict[str, Any]:
    """
    Return the logged-in user based on the session.

    - Login writes:
        request.session["user_id"] = user.id
        request.session["email"] = user.email

    - We expose that as a simple dict: {"id": ..., "email": ...}

    - If there is no valid session, we raise 401.
    - NO fallback to default user_id=3.
    """
    session = getattr(request, "session", None)
    if session is None:
        log.warning("get_current_user: request has no session attribute")
        raise _unauthorized()

    user_id = session.get("user_id")
    email = session.get("email")

    if not user_id:
        log.info(
            "get_current_user: no user_id in session; session keys=%s; query=%s",
            list(session.keys()),
            dict(request.query_params),
        )
        raise _unauthorized()

    user: Dict[str, Any] = {
        "id": user_id,
        "email": email,
    }

    log.debug("get_current_user: resolved user=%r", user)
    return user


def get_current_user_optional(request: Request) -> Optional[Dict[str, Any]]:
    """
    Optional version for endpoints where anonymous access is allowed.

    Returns:
        - {"id": ..., "email": ...} if logged in
        - None if there is no logged-in user
    """
    session = getattr(request, "session", None)
    if session is None:
        return None

    user_id = session.get("user_id")
    email = session.get("email")
    if not user_id:
        return None

    return {"id": user_id, "email": email}
