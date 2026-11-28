import hashlib
import os
import secrets
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from auth import hash_password, password_problem, verify_password
from db import get_db
from db_models import User, UserSession
from models import CurrentUser, LanguageUpdate, LoginRequest, SetupRequest, SetupStatus
from services.messages import http_error

router = APIRouter(prefix="/auth", tags=["auth"])

SESSION_COOKIE = "session"
SESSION_IDLE_TIMEOUT = timedelta(hours=1)
SESSION_MAX_AGE = timedelta(days=3)
SESSION_REFRESH_INTERVAL = timedelta(minutes=5)


def _cookie_secure() -> bool:
    value = os.environ.get("SESSION_COOKIE_SECURE")
    if value not in ("true", "false"):
        raise RuntimeError("SESSION_COOKIE_SECURE must be 'true' or 'false'")
    return value == "true"


COOKIE_SECURE = _cookie_secure()
_DUMMY_HASH = hash_password(secrets.token_urlsafe(16))


def _utcnow() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _next_expiry(created_at: datetime, now: datetime) -> datetime:
    return min(now + SESSION_IDLE_TIMEOUT, created_at + SESSION_MAX_AGE)


def _set_session_cookie(response: Response, token: str, expires_at: datetime, now: datetime) -> None:
    response.set_cookie(
        SESSION_COOKIE,
        token,
        max_age=int((expires_at - now).total_seconds()),
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
    )


def _unauthorized() -> HTTPException:
    return http_error(401, "not_logged_in")


def current_user(
    response: Response,
    session_token: str | None = Cookie(default=None, alias=SESSION_COOKIE),
    db: Session = Depends(get_db),
) -> User:
    if not session_token:
        raise _unauthorized()
    session = db.get(UserSession, _hash_token(session_token))
    now = _utcnow()
    if session is None or session.expires_at <= now:
        raise _unauthorized()

    next_expiry = _next_expiry(session.created_at, now)
    if next_expiry - session.expires_at >= SESSION_REFRESH_INTERVAL:
        session.expires_at = next_expiry
        db.commit()
        _set_session_cookie(response, session_token, next_expiry, now)

    return db.get(User, session.user_id)


@router.post("/login", response_model=CurrentUser)
def login(body: LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == body.username))
    password_ok = verify_password(user.password_hash if user else _DUMMY_HASH, body.password)
    if user is None or not password_ok:
        raise http_error(401, "invalid_credentials")

    _start_session(db, user, response)
    return _current_user_view(user)


def _start_session(db: Session, user: User, response: Response) -> None:
    now = _utcnow()
    db.execute(delete(UserSession).where(UserSession.user_id == user.id, UserSession.expires_at <= now))
    token = secrets.token_urlsafe(32)
    expires_at = _next_expiry(now, now)
    db.add(UserSession(token_hash=_hash_token(token), user_id=user.id, created_at=now, expires_at=expires_at))
    db.commit()
    _set_session_cookie(response, token, expires_at, now)


def _user_count(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(User))


@router.get("/setup", response_model=SetupStatus)
def setup_status(db: Session = Depends(get_db)):
    return SetupStatus(needs_setup=_user_count(db) == 0)


@router.post("/setup", response_model=CurrentUser, status_code=201)
def setup(body: SetupRequest, response: Response, db: Session = Depends(get_db)):
    if _user_count(db):
        raise http_error(409, "setup_done")
    problem = password_problem(body.password)
    if problem:
        raise http_error(422, problem)
    user = User(username=body.username, password_hash=hash_password(body.password), language=body.language)
    db.add(user)
    db.flush()
    if _user_count(db) != 1:
        db.rollback()
        raise http_error(409, "setup_done")
    _start_session(db, user, response)
    return _current_user_view(user)


@router.post("/logout", status_code=204)
def logout(
    session_token: str | None = Cookie(default=None, alias=SESSION_COOKIE),
    db: Session = Depends(get_db),
):
    if session_token:
        db.execute(delete(UserSession).where(UserSession.token_hash == _hash_token(session_token)))
        db.commit()
    response = Response(status_code=204)
    response.delete_cookie(SESSION_COOKIE, httponly=True, secure=COOKIE_SECURE, samesite="lax")
    return response


def _current_user_view(user: User) -> CurrentUser:
    return CurrentUser(id=user.id, username=user.username, language=user.language)


@router.get("/me", response_model=CurrentUser)
def me(user: User = Depends(current_user)):
    return _current_user_view(user)


@router.put("/me/language", response_model=CurrentUser)
def set_language(body: LanguageUpdate, user: User = Depends(current_user), db: Session = Depends(get_db)):
    user.language = body.language
    db.commit()
    return _current_user_view(user)
