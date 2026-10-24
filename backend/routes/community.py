"""
Farmer community: questions, field updates and photos shared between cotton
farmers, so they can talk inside CottonKavach instead of scattered WhatsApp
groups. Open to all of India; the feed shows the farmer's own district first.

Safety:
  - Authors are shown by first name and village or district only, never by
    mobile number.
  - Any farmer can report a post; it is hidden from everyone but its author
    once HIDE_AFTER_REPORTS different farmers have reported it.
  - Advice from other farmers is not checked by an expert; the app says so
    above every thread.
  - A moderator (MODERATOR_ACCESS_CODE, or the KVK expert code when that is
    empty) reviews reported and hidden posts and keeps, hides or deletes them.
"""
import datetime
import os
import secrets
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from database.db import get_db
from models.models import (
    CommunityLike,
    CommunityPost,
    CommunityReply,
    CommunityReport,
    FarmerProfile,
    User,
)

router = APIRouter(prefix="/api/community", tags=["community"])

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads" / "community"
PHOTO_TYPES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
MAX_PHOTO_BYTES = 8 * 1024 * 1024
MAX_BODY = 2000
MAX_POSTS_PER_DAY = 20
PAGE_SIZE = 30
HIDE_AFTER_REPORTS = 3

TOPICS = ("crop", "pests", "market", "weather", "schemes", "general")
REPORT_REASONS = ("wrong_advice", "rude", "selling", "spam", "other")


class ReplyIn(BaseModel):
    user_id: str
    body: str = Field(..., min_length=1, max_length=MAX_BODY)


class UserRef(BaseModel):
    user_id: str


class ReportIn(BaseModel):
    user_id: str
    reason: Literal[REPORT_REASONS]


def _require_user(db: Session, user_id: str) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Farmer not found. Verify OTP first.")
    return user


def _profile(db: Session, user_id: str) -> FarmerProfile | None:
    return db.query(FarmerProfile).filter(FarmerProfile.user_id == user_id).first()


def _authors(db: Session, user_ids: set[str]) -> dict[str, dict]:
    profiles = db.query(FarmerProfile).filter(FarmerProfile.user_id.in_(user_ids)).all() if user_ids else []
    by_user = {p.user_id: p for p in profiles}
    out = {}
    for uid in user_ids:
        p = by_user.get(uid)
        out[uid] = {
            "name": p.name.split()[0] if p and p.name and p.name.split() else None,
            "place": (p.village or p.district) if p else None,
            "district": p.district if p else None,
        }
    return out


def _visible(post: CommunityPost, user_id: str) -> bool:
    return not post.hidden or post.user_id == user_id


def _get_post(db: Session, post_id: str, user_id: str) -> CommunityPost:
    post = db.query(CommunityPost).filter(CommunityPost.id == post_id).first()
    if not post or not _visible(post, user_id):
        raise HTTPException(status_code=404, detail="Post not found.")
    return post


def _iso(dt: datetime.datetime) -> str:
    return dt.isoformat() + "Z"  # stored as UTC


def _serialize_post(post: CommunityPost, user_id: str, author: dict) -> dict:
    return {
        "id": post.id,
        "topic": post.topic,
        "body": post.body,
        "has_image": bool(post.image_filename),
        "author": author,
        "district": post.district,
        "state": post.state,
        "created_at": _iso(post.created_at),
        "is_mine": post.user_id == user_id,
        "hidden": bool(post.hidden),
        "like_count": len(post.likes),
        "liked_by_me": any(like.user_id == user_id for like in post.likes),
        "reply_count": len(post.replies),
        "reported_by_me": any(r.user_id == user_id for r in post.reports),
    }


def _feed_query(db: Session, user_id: str, profile: FarmerProfile | None, scope: str, topic: str | None, mine: bool):
    query = db.query(CommunityPost).filter((CommunityPost.hidden.is_not(True)) | (CommunityPost.user_id == user_id))
    if mine:
        query = query.filter(CommunityPost.user_id == user_id)
    elif scope == "near" and profile and profile.district:
        query = query.filter(func.lower(CommunityPost.district) == profile.district.strip().lower())
    elif scope in ("near", "state") and profile and profile.state:
        query = query.filter(CommunityPost.state == profile.state)
    if topic:
        query = query.filter(CommunityPost.topic == topic)
    return query


@router.get("/posts")
def list_posts(
    user_id: str,
    scope: Literal["near", "state", "all"] = "near",
    topic: str | None = Query(None, pattern="^(" + "|".join(TOPICS) + ")$"),
    mine: bool = False,
    before: datetime.datetime | None = Query(None, description="created_at of the last post already shown"),
    db: Session = Depends(get_db),
):
    """
    Newest posts first. `near` = the farmer's district (or state if no
    district is set), `state` = their state, `all` = all of India.
    """
    _require_user(db, user_id)
    profile = _profile(db, user_id)

    query = _feed_query(db, user_id, profile, scope, topic, mine)
    if before:
        query = query.filter(CommunityPost.created_at < before.replace(tzinfo=None))

    posts = query.order_by(CommunityPost.created_at.desc()).limit(PAGE_SIZE).all()
    authors = _authors(db, {p.user_id for p in posts})
    return {
        "posts": [_serialize_post(p, user_id, authors[p.user_id]) for p in posts],
        "has_more": len(posts) == PAGE_SIZE,
        "district": profile.district if profile else None,
        "state": profile.state if profile else None,
    }


@router.get("/posts/new-count")
def new_post_count(
    user_id: str,
    since: datetime.datetime,
    scope: Literal["near", "state", "all"] = "near",
    topic: str | None = Query(None, pattern="^(" + "|".join(TOPICS) + ")$"),
    mine: bool = False,
    db: Session = Depends(get_db),
):
    """How many posts by others in this feed are newer than `since` (the newest one shown), for live updates."""
    _require_user(db, user_id)
    query = _feed_query(db, user_id, _profile(db, user_id), scope, topic, mine)
    if since.tzinfo:
        since = since.astimezone(datetime.timezone.utc).replace(tzinfo=None)
    return {"count": query.filter(CommunityPost.created_at > since, CommunityPost.user_id != user_id).count()}


@router.post("/posts", status_code=201)
async def create_post(
    user_id: str = Form(...),
    body: str = Form(..., min_length=1, max_length=MAX_BODY),
    topic: str = Form("general", pattern="^(" + "|".join(TOPICS) + ")$"),
    image: UploadFile | None = File(None),
    db: Session = Depends(get_db),
):
    _require_user(db, user_id)
    body = body.strip()
    if not body:
        raise HTTPException(status_code=400, detail="Write something before posting.")

    since = datetime.datetime.utcnow() - datetime.timedelta(days=1)
    today_count = (
        db.query(func.count(CommunityPost.id))
        .filter(CommunityPost.user_id == user_id, CommunityPost.created_at >= since)
        .scalar()
    )
    if today_count >= MAX_POSTS_PER_DAY:
        raise HTTPException(status_code=429, detail="You have posted a lot today. Please try again tomorrow.")

    data = None
    if image is not None and image.filename:
        if image.content_type not in PHOTO_TYPES:
            raise HTTPException(status_code=400, detail="Please upload a JPEG, PNG or WebP photo.")
        data = await image.read()
        if len(data) > MAX_PHOTO_BYTES:
            raise HTTPException(status_code=400, detail="The photo is too large (8 MB maximum).")

    profile = _profile(db, user_id)
    post = CommunityPost(
        user_id=user_id,
        topic=topic,
        body=body,
        state=profile.state if profile else None,
        district=profile.district.strip() if profile and profile.district else None,
    )
    db.add(post)
    db.flush()  # assigns post.id for the file name

    if data:
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        post.image_filename = f"{post.id}{PHOTO_TYPES[image.content_type]}"
        (UPLOAD_DIR / post.image_filename).write_bytes(data)

    db.commit()
    db.refresh(post)
    return _serialize_post(post, user_id, _authors(db, {user_id})[user_id])


@router.get("/posts/{post_id}")
def get_post(post_id: str, user_id: str, db: Session = Depends(get_db)):
    """A post with all its replies, oldest reply first."""
    _require_user(db, user_id)
    post = _get_post(db, post_id, user_id)
    replies = sorted(post.replies, key=lambda r: r.created_at)
    authors = _authors(db, {post.user_id} | {r.user_id for r in replies})
    return {
        **_serialize_post(post, user_id, authors[post.user_id]),
        "replies": [
            {
                "id": r.id,
                "body": r.body,
                "author": authors[r.user_id],
                "created_at": _iso(r.created_at),
                "is_mine": r.user_id == user_id,
            }
            for r in replies
        ],
    }


@router.get("/posts/{post_id}/image")
def get_post_image(post_id: str, db: Session = Depends(get_db)):
    post = db.query(CommunityPost).filter(CommunityPost.id == post_id, CommunityPost.hidden.is_not(True)).first()
    if not post or not post.image_filename:
        raise HTTPException(status_code=404, detail="Photo not found.")
    return FileResponse(UPLOAD_DIR / post.image_filename)


@router.delete("/posts/{post_id}", status_code=204)
def delete_post(post_id: str, user_id: str, db: Session = Depends(get_db)):
    post = db.query(CommunityPost).filter(CommunityPost.id == post_id, CommunityPost.user_id == user_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found.")
    if post.image_filename:
        (UPLOAD_DIR / post.image_filename).unlink(missing_ok=True)
    db.delete(post)
    db.commit()


@router.post("/posts/{post_id}/replies", status_code=201)
def add_reply(post_id: str, payload: ReplyIn, db: Session = Depends(get_db)):
    _require_user(db, payload.user_id)
    post = _get_post(db, post_id, payload.user_id)
    body = payload.body.strip()
    if not body:
        raise HTTPException(status_code=400, detail="Write something before replying.")
    reply = CommunityReply(post_id=post.id, user_id=payload.user_id, body=body)
    db.add(reply)
    db.commit()
    return {"id": reply.id}


@router.delete("/posts/{post_id}/replies/{reply_id}", status_code=204)
def delete_reply(post_id: str, reply_id: str, user_id: str, db: Session = Depends(get_db)):
    reply = (
        db.query(CommunityReply)
        .filter(CommunityReply.id == reply_id, CommunityReply.post_id == post_id, CommunityReply.user_id == user_id)
        .first()
    )
    if not reply:
        raise HTTPException(status_code=404, detail="Reply not found.")
    db.delete(reply)
    db.commit()


@router.post("/posts/{post_id}/like")
def toggle_like(post_id: str, payload: UserRef, db: Session = Depends(get_db)):
    """Mark a post as useful, or take the mark back."""
    _require_user(db, payload.user_id)
    post = _get_post(db, post_id, payload.user_id)
    existing = next((like for like in post.likes if like.user_id == payload.user_id), None)
    if existing:
        db.delete(existing)
    else:
        db.add(CommunityLike(post_id=post.id, user_id=payload.user_id))
    db.commit()
    db.refresh(post)
    return {"liked": existing is None, "like_count": len(post.likes)}


@router.post("/posts/{post_id}/report")
def report_post(post_id: str, payload: ReportIn, db: Session = Depends(get_db)):
    _require_user(db, payload.user_id)
    post = _get_post(db, post_id, payload.user_id)
    if post.user_id == payload.user_id:
        raise HTTPException(status_code=400, detail="You cannot report your own post.")
    if not any(r.user_id == payload.user_id for r in post.reports):
        db.add(CommunityReport(post_id=post.id, user_id=payload.user_id, reason=payload.reason))
        db.flush()
        db.refresh(post)
        if len({r.user_id for r in post.reports}) >= HIDE_AFTER_REPORTS:
            post.hidden = True
        db.commit()
    return {"reported": True}


# ---------------------------------------------------------------- moderation

MODERATION_ACTIONS = ("keep", "hide", "delete")


def require_moderator(x_moderator_code: str | None = Header(None), code: str | None = Query(None)):
    expected = os.getenv("MODERATOR_ACCESS_CODE", "") or os.getenv("EXPERT_ACCESS_CODE", "")
    if not expected:
        raise HTTPException(status_code=503, detail="Moderation is not set up (MODERATOR_ACCESS_CODE is empty).")
    if not secrets.compare_digest(x_moderator_code or code or "", expected):
        raise HTTPException(status_code=401, detail="Wrong moderator access code.")


class ModerationIn(BaseModel):
    action: Literal[MODERATION_ACTIONS]


@router.get("/moderation/posts", dependencies=[Depends(require_moderator)])
def moderation_queue(status: Literal["reported", "hidden"] = "reported", db: Session = Depends(get_db)):
    """`reported`: posts with reports a moderator has not reviewed; `hidden`: posts hidden now."""
    query = db.query(CommunityPost)
    if status == "hidden":
        query = query.filter(CommunityPost.hidden.is_(True))
    else:
        # "keep" clears a post's reports, so any reports on a kept post are new.
        query = query.filter(
            CommunityPost.reports.any(),
            CommunityPost.moderated_at.is_(None) | (CommunityPost.moderation == "keep"),
        )
    posts = query.order_by(CommunityPost.created_at.desc()).limit(100).all()
    authors = _authors(db, {p.user_id for p in posts})
    out = []
    for post in posts:
        reasons: dict[str, int] = {}
        for report in post.reports:
            reasons[report.reason] = reasons.get(report.reason, 0) + 1
        out.append({
            **_serialize_post(post, "", authors[post.user_id]),
            "report_count": len(post.reports),
            "report_reasons": reasons,
            "moderation": post.moderation,
        })
    return out


@router.get("/moderation/posts/{post_id}/image", dependencies=[Depends(require_moderator)])
def moderation_image(post_id: str, db: Session = Depends(get_db)):
    post = db.query(CommunityPost).filter(CommunityPost.id == post_id).first()
    if not post or not post.image_filename:
        raise HTTPException(status_code=404, detail="Photo not found.")
    return FileResponse(UPLOAD_DIR / post.image_filename)


@router.post("/moderation/posts/{post_id}", dependencies=[Depends(require_moderator)])
def moderate_post(post_id: str, payload: ModerationIn, db: Session = Depends(get_db)):
    """keep: show it again and clear its reports; hide: hide it from everyone but the author; delete: remove it."""
    post = db.query(CommunityPost).filter(CommunityPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found.")
    if payload.action == "delete":
        if post.image_filename:
            (UPLOAD_DIR / post.image_filename).unlink(missing_ok=True)
        db.delete(post)
    else:
        post.hidden = payload.action == "hide"
        post.moderation = payload.action
        post.moderated_at = datetime.datetime.utcnow()
        if payload.action == "keep":
            for report in list(post.reports):
                db.delete(report)
    db.commit()
    return {"post_id": post_id, "action": payload.action}
