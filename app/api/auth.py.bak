from typing import Optional

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse, HTMLResponse
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.api.deps import get_db
from app.models.user import User
from app.core.security import verify_password

router = APIRouter()


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """
    Render the login form.
    """
    # If already logged in, go straight to app summary
    user_id = request.session.get("user_id")
    if user_id:
        return RedirectResponse(
            url=f"/app/summary?tax_year=2025", status_code=303
        )

    # Very small inline HTML; will be wrapped by base.html later if you like
    return HTMLResponse(
        """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Login - Canada Tax App</title>
            <meta charset="utf-8" />
            <style>
                body { font-family: system-ui, sans-serif; background:#f5f5f5; margin:0; padding:0; }
                .container { max-width: 420px; margin: 80px auto; background:white;
                             padding: 24px 28px; border-radius: 12px; box-shadow:0 8px 20px rgba(0,0,0,0.08); }
                h1 { margin-top:0; font-size: 1.4rem; }
                label { display:block; margin-top:12px; font-size:0.9rem; }
                input[type="email"], input[type="password"] {
                    width:100%; padding:8px 10px; border-radius:8px;
                    border:1px solid #ccc; font-size:0.95rem;
                }
                button {
                    margin-top:18px; width:100%; padding:10px;
                    border:none; border-radius:8px;
                    background:#2563eb; color:white; font-weight:600; cursor:pointer;
                }
                button:hover { background:#1d4ed8; }
                .error { margin-top:10px; color:#b91c1c; font-size:0.85rem; }
                .hint { margin-top:18px; font-size:0.80rem; color:#4b5563; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Sign in to Canada Tax App</h1>
                <form method="post" action="/login">
                    <label for="email">Email</label>
                    <input id="email" name="email" type="email" required />

                    <label for="password">Password</label>
                    <input id="password" name="password" type="password" required />

                    <button type="submit">Sign in</button>
                </form>
                <p class="hint">
                    This is a private beta. Ask the administrator to create an account for you.
                </p>
            </div>
        </body>
        </html>
        """
    )


@router.post("/login")
async def login_post(
    request: Request,
    db: Session = Depends(get_db),
    email: str = Form(...),
    password: str = Form(...),
):
    """
    Process login: verify email + password, set session cookie and redirect.
    """
    stmt = select(User).where(User.email == email)
    user: Optional[User] = db.execute(stmt).scalar_one_or_none()

    if not user or not verify_password(password, user.hashed_password):
        # Re-render inline with error (simple and good enough for now)
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Login - Canada Tax App</title>
            <meta charset="utf-8" />
        </head>
        <body style="font-family:system-ui,sans-serif;background:#f5f5f5;margin:0;padding:0;">
            <div style="max-width:420px;margin:80px auto;background:white;padding:24px 28px;
                        border-radius:12px;box-shadow:0 8px 20px rgba(0,0,0,0.08);">
                <h1 style="margin-top:0;font-size:1.4rem;">Sign in to Canada Tax App</h1>
                <form method="post" action="/login">
                    <label>Email</label>
                    <input name="email" type="email" value="{email}" required
                           style="width:100%;padding:8px 10px;border-radius:8px;border:1px solid #ccc;" />
                    <label style="display:block;margin-top:12px;">Password</label>
                    <input name="password" type="password" required
                           style="width:100%;padding:8px 10px;border-radius:8px;border:1px solid #ccc;" />
                    <button type="submit"
                            style="margin-top:18px;width:100%;padding:10px;border:none;border-radius:8px;
                                   background:#2563eb;color:white;font-weight:600;cursor:pointer;">
                        Sign in
                    </button>
                </form>
                <p style="margin-top:10px;color:#b91c1c;font-size:0.85rem;">
                    Invalid email or password.
                </p>
            </div>
        </body>
        </html>
        """
        return HTMLResponse(html, status_code=400)

    # Success: store user_id in session
    request.session["user_id"] = user.id
    request.session["email"] = user.email

    # Redirect to main app shell
    return RedirectResponse(url="/app/summary?tax_year=2025", status_code=303)


@router.get("/logout")
async def logout(request: Request):
    """
    Clear session and redirect to login.
    """
    request.session.clear()
    return RedirectResponse(url="/login", status_code=303)
