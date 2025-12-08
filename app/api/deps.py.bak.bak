from typing import Generator, Dict, Any

from fastapi import Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.db.session import SessionLocal  # existing DB session factory


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that yields a DB session and ensures it is closed.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Reads user_id from the signed session cookie and loads the user row.
    Returns a dict like {"id": 2, "email": "..."}.

    Raises 401 if not logged in.
    """
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    row = db.execute(
        text(
            "SELECT id, email, province_of_residence "
            "FROM users WHERE id = :uid"
        ),
        {"uid": user_id},
    ).mappings().first()

    if not row:
        # Session has stale user_id
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    return dict(row)
