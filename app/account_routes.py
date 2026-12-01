"""Account HTTP boundary: cookies, cross-origin protection and session checks."""
from urllib.parse import urlsplit

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.responses import JSONResponse
from starlette.background import BackgroundTask
from starlette.concurrency import run_in_threadpool

from . import accounts, email_auth, mailer


def install(app):
    accounts.init_db()
    email_auth.install(app)

    @app.middleware("http")
    async def account_boundary(request: Request, call_next):
        path = request.url.path
        if not path.startswith("/api/"):
            response = await call_next(request)
            if path in {"/", "/app"}:
                response.headers["Cache-Control"] = "no-cache"
            return response
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            origin = request.headers.get("origin")
            same_host = not origin or urlsplit(origin).netloc == request.headers.get("host")
            if not same_host or request.headers.get("x-coteach-request") != "1":
                return JSONResponse(status_code=403, content={"detail": "auth_origin"})
        request.state.account = await run_in_threadpool(accounts.resolve_session, request.cookies.get(accounts.COOKIE))
        public = {"/api/config", "/api/health", "/api/rubric", "/api/auth/login", "/api/auth/register", "/api/auth/me", "/api/ranks", "/api/leaderboard", "/api/samples",
            "/api/auth/password-reset/request", "/api/auth/password-reset/confirm"}
        if path not in public and request.state.account is None:
            return JSONResponse(status_code=401, content={"detail": "auth_required"}, headers={"Cache-Control": "no-store"})
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(RequestValidationError)
    async def validation_error(request, exc):
        if request.url.path.startswith("/api/auth/"):
            return JSONResponse(status_code=422, content={"detail": "auth_fields"})
        return await request_validation_exception_handler(request, exc)

    def sign_in_response(request, account, remember):
        token = accounts.create_session(account, remember, request.cookies.get(accounts.COOKIE))
        response = JSONResponse({"account": accounts.public_account(account)})
        response.set_cookie(accounts.COOKIE, token, httponly=True, secure=accounts.secure_cookie(request),
            samesite="lax", path="/", max_age=accounts.REMEMBER_SECONDS if remember else None)
        return response

    @app.post("/api/auth/register")
    async def register(payload: accounts.Register, request: Request):
        account = await run_in_threadpool(accounts.register, payload, request.client.host if request.client else "unknown")
        response = sign_in_response(request, account, payload.remember)
        if mailer.enabled():
            # Sent after the response; a mail failure can never break registration.
            response.background = BackgroundTask(email_auth.send_verification_safe, account)
        return response

    @app.post("/api/auth/login")
    async def login(payload: accounts.Login, request: Request):
        account = await run_in_threadpool(accounts.login, payload, request.client.host if request.client else "unknown")
        return sign_in_response(request, account, payload.remember)

    @app.get("/api/auth/me")
    def me(request: Request):
        return {"account": accounts.public_account(accounts.current(request))}

    @app.patch("/api/auth/profile")
    def update_profile(payload: accounts.ProfileUpdate, request: Request):
        account = accounts.update_profile(accounts.current(request), payload)
        return {"account": accounts.public_account(account)}

    @app.post("/api/auth/logout")
    def logout(request: Request):
        accounts.logout(request.cookies.get(accounts.COOKIE))
        response = JSONResponse({"ok": True})
        response.delete_cookie(accounts.COOKIE, path="/", secure=accounts.secure_cookie(request), httponly=True, samesite="lax")
        return response

    @app.get("/api/profile")
    def profile(request: Request, timezone_offset: int = 0):
        return accounts.profile(accounts.current(request), timezone_offset)

    @app.get("/api/ranks")
    def ranks():
        return accounts.ranks_catalog()

    @app.get("/api/leaderboard")
    def leaderboard(request: Request, context: str = "all", limit: int = 20, language: str = "ru"):
        account = getattr(request.state, "account", None)
        return accounts.leaderboard(context=context, limit=limit, current_account=account, language=language)
