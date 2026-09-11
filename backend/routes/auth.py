import os

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from twilio.rest import Client

from database.db import get_db
from models.models import User
from models.schemas import (
    SendOtpRequest,
    VerifyOtpRequest,
    VerifyOtpResponse,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_VERIFY_SERVICE_SID = os.getenv("TWILIO_VERIFY_SERVICE_SID")


def get_twilio_client():
    if not TWILIO_ACCOUNT_SID or not TWILIO_AUTH_TOKEN:
        raise RuntimeError(
            "Twilio Account SID or Auth Token is not configured."
        )

    return Client(
        TWILIO_ACCOUNT_SID,
        TWILIO_AUTH_TOKEN,
    )


def normalize_mobile(mobile: str) -> str:
    """
    KapasKavach currently accepts 10-digit Indian mobile numbers.
    Twilio Verify expects E.164 format.
    """

    mobile = mobile.strip()

    if not mobile.isdigit() or len(mobile) != 10:
        raise HTTPException(
            status_code=400,
            detail="Enter a valid 10-digit mobile number.",
        )

    return f"+91{mobile}"


@router.post("/send-otp")
def send_otp(payload: SendOtpRequest):

    if not TWILIO_VERIFY_SERVICE_SID:
        raise HTTPException(
            status_code=500,
            detail="Twilio Verify Service is not configured.",
        )

    phone_number = normalize_mobile(payload.mobile)

    try:
        client = get_twilio_client()

        verification = (
            client.verify.v2
            .services(TWILIO_VERIFY_SERVICE_SID)
            .verifications
            .create(
                to=phone_number,
                channel="sms",
            )
        )

        return {
            "status": verification.status,
            "channel": "sms",
            "mobile": payload.mobile,
        }

    except Exception as exc:
        print(f"Twilio send OTP error: {exc}")

        raise HTTPException(
            status_code=502,
            detail="Unable to send OTP. Please try again.",
        ) from exc


@router.post(
    "/verify-otp",
    response_model=VerifyOtpResponse,
)
def verify_otp(
    payload: VerifyOtpRequest,
    db: Session = Depends(get_db),
):

    if not TWILIO_VERIFY_SERVICE_SID:
        raise HTTPException(
            status_code=500,
            detail="Twilio Verify Service is not configured.",
        )

    phone_number = normalize_mobile(payload.mobile)

    if not payload.otp.isdigit() or not 4 <= len(payload.otp) <= 10:
        raise HTTPException(
            status_code=400,
            detail="Enter a valid OTP.",
        )

    try:
        client = get_twilio_client()

        check = (
            client.verify.v2
            .services(TWILIO_VERIFY_SERVICE_SID)
            .verification_checks
            .create(
                to=phone_number,
                code=payload.otp,
            )
        )

    except Exception as exc:
        print(f"Twilio verify OTP error: {exc}")

        raise HTTPException(
            status_code=502,
            detail="Unable to verify OTP. Please try again.",
        ) from exc

    if check.status != "approved":
        raise HTTPException(
            status_code=400,
            detail="Incorrect or expired OTP.",
        )

    user = (
        db.query(User)
        .filter(User.mobile == payload.mobile)
        .first()
    )

    is_new = False

    if not user:
        user = User(mobile=payload.mobile)
        db.add(user)
        db.commit()
        db.refresh(user)
        is_new = True

    return VerifyOtpResponse(
        user_id=user.id,
        mobile=user.mobile,
        is_new_user=is_new,
    )