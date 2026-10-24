"""
Sign-in sessions: each sign-in gets a random token, and every request that
names a farmer (`user_id` in the path, query or body) must carry that
farmer's token. Without it, anyone who knew or guessed a farmer's id could
read their profile, diary, claims and complaints, or post as them.

The app sends the token as `Authorization: Bearer <token>`; photo links that
an <img> tag loads carry it as `?token=`. Only a SHA-256 hash of each token
is stored. Sign-out deletes the session.

AUTH_REQUIRED=false (backend/.env) switches the check off, e.g. for tests.
"""
import datetime
import hashlib
import os
import secrets

from fastapi import HTTPException, Request
from sqlalchemy.orm import Session

from database.db import SessionLocal
from models.models import UserSession

SESSION_DAYS = 180


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def auth_required() -> bool:
    return os.getenv("AUTH_REQUIRED", "true").lower() == "true"


def create(db: Session, user_id: str) -> str:
    token = secrets.token_urlsafe(32)
    db.add(UserSession(user_id=user_id, token_hash=_hash(token)))
    db.commit()
    return token


def user_for(db: Session, token: str | None) -> str | None:
    if not token:
        return None
    session = db.query(UserSession).filter(UserSession.token_hash == _hash(token)).first()
    if not session:
        return None
    now = datetime.datetime.utcnow()
    if session.created_at < now - datetime.timedelta(days=SESSION_DAYS):
        db.delete(session)
        db.commit()
        return None
    session.last_used_at = now
    db.commit()
    return session.user_id


def revoke(db: Session, token: str | None) -> None:
    if token:
        db.query(UserSession).filter(UserSession.token_hash == _hash(token)).delete()
        db.commit()


def token_from(request: Request) -> str | None:
    header = request.headers.get("authorization", "")
    if header.lower().startswith("bearer "):
        return header[7:].strip()
    return request.query_params.get("token")


async def _body_user_id(request: Request) -> str | None:
    if request.method not in ("POST", "PUT", "PATCH", "DELETE"):
        return None
    content_type = request.headers.get("content-type", "")
    try:
        if content_type.startswith("application/json"):
            body = await request.json()
            return body.get("user_id") if isinstance(body, dict) else None
        if content_type.startswith(("multipart/form-data", "application/x-www-form-urlencoded")):
            return (await request.form()).get("user_id")
    except ValueError:
        return None  # malformed body: the endpoint reports it
    return None


async def require_owner(request: Request) -> None:
    """Router dependency: a request naming a farmer must carry that farmer's token."""

    if not auth_required():
        return
    named = {
        request.path_params.get("user_id"),
        request.query_params.get("user_id"),
        await _body_user_id(request),
    } - {None, ""}
    if not named:
        return  # public endpoint (prices, news, label check …)

    db = SessionLocal()
    try:
        signed_in = user_for(db, token_from(request))
    finally:
        db.close()
    if not signed_in:
        raise HTTPException(status_code=401, detail="Please sign in again.")
    if named != {signed_in}:
        raise HTTPException(status_code=403, detail="This belongs to another farmer.")
