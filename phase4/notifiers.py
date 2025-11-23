# phase4/notifiers.py
import os
from datetime import datetime, timezone
from typing import Optional

# Environment variables
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_FROM_NUMBER = os.getenv("TWILIO_FROM_NUMBER")
ALERT_SMS_TO = os.getenv("ALERT_SMS_TO")

SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")
ALERT_EMAIL_FROM = os.getenv("ALERT_EMAIL_FROM")
ALERT_EMAIL_TO = os.getenv("ALERT_EMAIL_TO")

USE_MOCK = not (TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN and SENDGRID_API_KEY)

def send_sms_via_twilio(to_number: str, body: str) -> bool:
    """Send SMS via Twilio or fallback to mock mode."""
    if USE_MOCK:
        print(f"[MOCK SMS] → {to_number}: {body}")
        return True
    from twilio.rest import Client
    client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
    msg = client.messages.create(
        body=body,
        from_=TWILIO_FROM_NUMBER,
        to=to_number
    )
    print(f"✅ SMS sent → SID: {msg.sid}")
    return bool(msg.sid)

