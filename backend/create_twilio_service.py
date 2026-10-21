import os
from dotenv import load_dotenv

try:
    from twilio.rest import Client  # type: ignore
except ImportError as exc:
    raise ImportError(
        "The Twilio package is required. Install it with `pip install twilio`."
    ) from exc

load_dotenv()

account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")

if not account_sid or not auth_token:
    raise RuntimeError(
        "TWILIO_ACCOUNT_SID or TWILIO_AUTH_TOKEN is missing from .env"
    )

client = Client(account_sid, auth_token)

service = client.verify.v2.services.create(
    friendly_name="CottonKavach OTP"
)

print()
print("========================================")
print("Verify Service created successfully!")
print("Service SID:")
print(service.sid)
print("========================================")