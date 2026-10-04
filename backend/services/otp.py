"""
Sign-in codes (OTP) without depending on one SMS company.

We generate the 6-digit code, store only its salted hash, and check it
ourselves (5-minute expiry, limited attempts, resend cooldown). Sending is
a small pluggable step chosen by OTP_PROVIDER in backend/.env:

  console  Free, for development: the code is printed in the backend
           terminal instead of being texted.
  2factor  2Factor.in (India): cheap per SMS, pre-approved OTP templates,
           so no DLT registration of your own. Needs TWOFACTOR_API_KEY.
  twilio   Twilio Verify, which generates and checks its own codes.
  none     OTP sign-in switched off (use mobile + PIN instead).
"""
import datetime
import hashlib
import hmac
import logging
import os
import secrets

import httpx
from sqlalchemy.orm import Session

from models.models import OtpCode

logger = logging.getLogger(__name__)

CODE_LENGTH = 6
CODE_TTL = datetime.timedelta(minutes=5)
RESEND_COOLDOWN = datetime.timedelta(seconds=30)
MAX_SENDS_PER_HOUR = 5
MAX_ATTEMPTS = 5

PBKDF2_ITERATIONS = 200_000


class OtpError(Exception):
    """A user-facing problem: wait before resending, wrong code, provider down."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.status_code = status_code


# ------------------------------------------------------------- hashing (also used for PINs)

def hash_secret(secret: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", secret.encode(), bytes.fromhex(salt), PBKDF2_ITERATIONS).hex()
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt}${digest}"


def verify_secret(secret: str, stored: str | None) -> bool:
    if not stored:
        return False
    try:
        _, iterations, salt, digest = stored.split("$")
    except ValueError:
        return False
    candidate = hashlib.pbkdf2_hmac("sha256", secret.encode(), bytes.fromhex(salt), int(iterations)).hex()
    return hmac.compare_digest(candidate, digest)


# ------------------------------------------------------------- providers

def provider() -> str:
    return os.getenv("OTP_PROVIDER", "none").strip().lower()


def enabled() -> bool:
    return provider() in ("console", "2factor", "twilio")


def _send_console(mobile: str, code: str):
    # Development only: shows up in the uvicorn terminal.
    print(f"\n[OTP] Sign-in code for +91 {mobile}: {code}  (OTP_PROVIDER=console — not sent by SMS)\n", flush=True)


def _send_2factor(mobile: str, code: str):
    api_key = os.getenv("TWOFACTOR_API_KEY", "").strip()
    if not api_key:
        raise OtpError("SMS is not set up (TWOFACTOR_API_KEY is empty).", 503)

    template = os.getenv("TWOFACTOR_TEMPLATE", "").strip()
    url = f"https://2factor.in/API/V1/{api_key}/SMS/+91{mobile}/{code}"
    if template:
        url += f"/{template}"

    try:
        response = httpx.get(url, timeout=20)
        body = response.json()
    except (httpx.HTTPError, ValueError) as exc:
        logger.warning("2Factor request failed: %s", exc)
        raise OtpError("Could not send the SMS. Please try again.", 502) from exc

    if body.get("Status") != "Success":
        logger.warning("2Factor refused: %s", body.get("Details"))
        raise OtpError("Could not send the SMS. Please try again.", 502)


def _twilio_client():
    from twilio.rest import Client  # imported lazily: only needed for this provider

    sid, token = os.getenv("TWILIO_ACCOUNT_SID"), os.getenv("TWILIO_AUTH_TOKEN")
    if not sid or not token or not os.getenv("TWILIO_VERIFY_SERVICE_SID"):
        raise OtpError("SMS is not set up (Twilio settings are empty).", 503)
    return Client(sid, token)


# ------------------------------------------------------------- send / verify

def send_code(db: Session, mobile: str):
    """Create and send a code for a 10-digit Indian mobile number."""

    name = provider()
    if name == "twilio":
        try:
            _twilio_client().verify.v2.services(os.getenv("TWILIO_VERIFY_SERVICE_SID")).verifications.create(
                to=f"+91{mobile}", channel="sms"
            )
        except OtpError:
            raise
        except Exception as exc:
            logger.warning("Twilio send failed: %s", exc)
            raise OtpError("Could not send the SMS. Please try again.", 502) from exc
        return

    if name not in ("console", "2factor"):
        raise OtpError("OTP sign-in is switched off. Please sign in with your mobile and PIN.", 503)

    now = datetime.datetime.utcnow()
    recent = (
        db.query(OtpCode)
        .filter(OtpCode.mobile == mobile, OtpCode.created_at >= now - datetime.timedelta(hours=1))
        .order_by(OtpCode.created_at.desc())
        .all()
    )
    if recent and now - recent[0].created_at < RESEND_COOLDOWN:
        wait = int((RESEND_COOLDOWN - (now - recent[0].created_at)).total_seconds()) + 1
        raise OtpError(f"Please wait {wait} seconds before asking for a new code.", 429)
    if len(recent) >= MAX_SENDS_PER_HOUR:
        raise OtpError("Too many codes requested. Please try again in an hour.", 429)

    code = f"{secrets.randbelow(10 ** CODE_LENGTH):0{CODE_LENGTH}d}"

    # A new code replaces any earlier one for this number.
    db.query(OtpCode).filter(OtpCode.mobile == mobile, OtpCode.used.is_(False)).update({"used": True})
    db.add(OtpCode(mobile=mobile, code_hash=hash_secret(code), expires_at=now + CODE_TTL))
    db.commit()

    if name == "console":
        _send_console(mobile, code)
    else:
        _send_2factor(mobile, code)


def check_code(db: Session, mobile: str, code: str) -> bool:
    """True if `code` is the current, unexpired code for `mobile` (one use only)."""

    if provider() == "twilio":
        try:
            check = _twilio_client().verify.v2.services(os.getenv("TWILIO_VERIFY_SERVICE_SID")).verification_checks.create(
                to=f"+91{mobile}", code=code
            )
        except OtpError:
            raise
        except Exception as exc:
            logger.warning("Twilio check failed: %s", exc)
            raise OtpError("Could not verify the code. Please try again.", 502) from exc
        return check.status == "approved"

    row = (
        db.query(OtpCode)
        .filter(OtpCode.mobile == mobile, OtpCode.used.is_(False))
        .order_by(OtpCode.created_at.desc())
        .first()
    )
    if not row or row.expires_at < datetime.datetime.utcnow():
        return False
    if (row.attempts or 0) >= MAX_ATTEMPTS:
        raise OtpError("Too many wrong tries. Please ask for a new code.", 429)

    if verify_secret(code, row.code_hash):
        row.used = True
        db.commit()
        return True

    row.attempts = (row.attempts or 0) + 1
    db.commit()
    return False
