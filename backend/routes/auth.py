"""
Sign-in. Three ways in, each switchable in backend/.env:

  - Mobile + PIN: no SMS, no cost. The farmer sets a 4-digit PIN once.
  - OTP by SMS: provider chosen by OTP_PROVIDER (see services/otp.py).
  - Demo login: a shared demo farmer, for local testing only.

GET /api/auth/config tells the app which of these to show.
"""
import datetime
import os
import re

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database.db import get_db
from models.models import User
from models.schemas import SendOtpRequest, VerifyOtpRequest, VerifyOtpResponse
from services import otp, sessions

router = APIRouter(prefix="/api/auth", tags=["auth"])

# Lets testers skip sign-in as a shared demo farmer. Keep it off for real users.
DEMO_LOGIN_ENABLED = os.getenv("DEMO_LOGIN_ENABLED", "false").lower() == "true"
DEMO_MOBILE = "0000000000"

PIN_LOGIN_ENABLED = os.getenv("PIN_LOGIN_ENABLED", "true").lower() == "true"
PIN_MAX_ATTEMPTS = 5
PIN_LOCK = datetime.timedelta(minutes=15)

MOBILE_RE = re.compile(r"^[6-9]\d{9}$")
PIN_RE = re.compile(r"^\d{4}$")


class PinRequest(BaseModel):
    mobile: str = Field(..., min_length=10, max_length=10)
    pin: str = Field(..., min_length=4, max_length=4)


def normalize_mobile(mobile: str) -> str:
    """A valid 10-digit Indian mobile number, or a 400."""
    mobile = mobile.strip()
    if not MOBILE_RE.match(mobile):
        raise HTTPException(status_code=400, detail="Enter a valid 10-digit mobile number.")
    return mobile


def _signed_in(db: Session, user: User, is_new: bool) -> VerifyOtpResponse:
    return VerifyOtpResponse(
        user_id=user.id,
        mobile=user.mobile,
        is_new_user=is_new or user.profile is None,
        token=sessions.create(db, user.id),
    )


def _get_or_create_user(db: Session, mobile: str) -> tuple[User, bool]:
    user = db.query(User).filter(User.mobile == mobile).first()
    if user:
        return user, False
    user = User(mobile=mobile)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user, True


@router.get("/config")
def auth_config():
    """Which sign-in options the app should show."""
    return {
        "demo_login": DEMO_LOGIN_ENABLED,
        "pin_login": PIN_LOGIN_ENABLED,
        "otp_login": otp.enabled(),
    }


# ---------------------------------------------------------------- demo

@router.post("/demo-login", response_model=VerifyOtpResponse)
def demo_login(db: Session = Depends(get_db)):
    """Sign in as the shared demo farmer. Only while DEMO_LOGIN_ENABLED=true."""
    if not DEMO_LOGIN_ENABLED:
        raise HTTPException(status_code=403, detail="Demo login is disabled.")
    user, is_new = _get_or_create_user(db, DEMO_MOBILE)
    return _signed_in(db, user, is_new)


# ---------------------------------------------------------------- mobile + PIN

@router.post("/pin/status")
def pin_status(payload: SendOtpRequest, db: Session = Depends(get_db)):
    """Whether this number already has a PIN (sign in) or needs one (create)."""
    if not PIN_LOGIN_ENABLED:
        raise HTTPException(status_code=403, detail="PIN sign-in is switched off.")
    mobile = normalize_mobile(payload.mobile)
    user = db.query(User).filter(User.mobile == mobile).first()
    return {"has_pin": bool(user and user.pin_hash)}


@router.post("/pin/register", response_model=VerifyOtpResponse)
def pin_register(payload: PinRequest, db: Session = Depends(get_db)):
    """Create an account (or add a PIN to one made by OTP) with a 4-digit PIN."""
    if not PIN_LOGIN_ENABLED:
        raise HTTPException(status_code=403, detail="PIN sign-in is switched off.")
    mobile = normalize_mobile(payload.mobile)
    if not PIN_RE.match(payload.pin):
        raise HTTPException(status_code=400, detail="The PIN must be 4 digits.")

    user, is_new = _get_or_create_user(db, mobile)
    if user.pin_hash:
        raise HTTPException(status_code=409, detail="This number already has a PIN. Please sign in.")

    user.pin_hash = otp.hash_secret(payload.pin)
    user.pin_failed_attempts = 0
    db.commit()
    return _signed_in(db, user, is_new)


@router.post("/pin/login", response_model=VerifyOtpResponse)
def pin_login(payload: PinRequest, db: Session = Depends(get_db)):
    if not PIN_LOGIN_ENABLED:
        raise HTTPException(status_code=403, detail="PIN sign-in is switched off.")
    mobile = normalize_mobile(payload.mobile)
    user = db.query(User).filter(User.mobile == mobile).first()
    if not user or not user.pin_hash:
        raise HTTPException(status_code=404, detail="No PIN set for this number yet. Please create one.")

    now = datetime.datetime.utcnow()
    if user.pin_locked_until and user.pin_locked_until > now:
        minutes = int((user.pin_locked_until - now).total_seconds() // 60) + 1
        raise HTTPException(status_code=429, detail=f"Too many wrong PINs. Try again in {minutes} minutes.")

    if not otp.verify_secret(payload.pin, user.pin_hash):
        user.pin_failed_attempts = (user.pin_failed_attempts or 0) + 1
        if user.pin_failed_attempts >= PIN_MAX_ATTEMPTS:
            user.pin_locked_until = now + PIN_LOCK
            user.pin_failed_attempts = 0
        db.commit()
        raise HTTPException(status_code=401, detail="Wrong PIN.")

    user.pin_failed_attempts = 0
    user.pin_locked_until = None
    db.commit()
    return _signed_in(db, user, False)


class PinResetRequest(PinRequest):
    otp: str = Field(..., min_length=4, max_length=10)


@router.post("/pin/reset", response_model=VerifyOtpResponse)
def pin_reset(payload: PinResetRequest, db: Session = Depends(get_db)):
    """Forgot PIN: prove the number with an SMS code, then set a new PIN."""
    if not PIN_LOGIN_ENABLED or not otp.enabled():
        raise HTTPException(status_code=403, detail="PIN reset needs SMS codes, which are switched off.")
    mobile = normalize_mobile(payload.mobile)
    if not PIN_RE.match(payload.pin):
        raise HTTPException(status_code=400, detail="The PIN must be 4 digits.")

    try:
        valid = otp.check_code(db, mobile, payload.otp.strip())
    except otp.OtpError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
    if not valid:
        raise HTTPException(status_code=400, detail="Incorrect or expired OTP.")

    user, is_new = _get_or_create_user(db, mobile)
    user.pin_hash = otp.hash_secret(payload.pin)
    user.pin_failed_attempts = 0
    user.pin_locked_until = None
    db.commit()
    return _signed_in(db, user, is_new)


# ---------------------------------------------------------------- OTP

@router.post("/send-otp")
def send_otp(payload: SendOtpRequest, db: Session = Depends(get_db)):
    mobile = normalize_mobile(payload.mobile)
    try:
        otp.send_code(db, mobile)
    except otp.OtpError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
    return {"status": "sent", "mobile": mobile, "provider": otp.provider()}


@router.post("/verify-otp", response_model=VerifyOtpResponse)
def verify_otp(payload: VerifyOtpRequest, db: Session = Depends(get_db)):
    mobile = normalize_mobile(payload.mobile)
    code = payload.otp.strip()
    if not code.isdigit() or not 4 <= len(code) <= 10:
        raise HTTPException(status_code=400, detail="Enter a valid OTP.")

    try:
        valid = otp.check_code(db, mobile, code)
    except otp.OtpError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
    if not valid:
        raise HTTPException(status_code=400, detail="Incorrect or expired OTP.")

    user, is_new = _get_or_create_user(db, mobile)
    return _signed_in(db, user, is_new)


@router.post("/logout")
def logout(request: Request, db: Session = Depends(get_db)):
    """End this device's session."""
    sessions.revoke(db, sessions.token_from(request))
    return {"status": "signed_out"}
