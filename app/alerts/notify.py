# phase4/notifiers.py
import os
from datetime import datetime, timezone
from typing import Optional

# Use env
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_FROM_NUMBER = os.getenv("TWILIO_FROM_NUMBER")
ALERT_SMS_TO = os.getenv("ALERT_SMS_TO")

SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")
ALERT_EMAIL_FROM = os.getenv("ALERT_EMAIL_FROM")
ALERT_EMAIL_TO = os.getenv("ALERT_EMAIL_TO")

# If keys are missing, operate in MOCK mode (safe)
USE_MOCK = not (TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN and SENDGRID_API_KEY)

def send_sms_via_twilio(to_number: str, body: str) -> bool:
    if USE_MOCK:
        print(f"[MOCK SMS] to={to_number} body={body}")
        return True
    from twilio.rest import Client
    client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
    msg = client.messages.create(body=body, from_=TWILIO_FROM_NUMBER, to=to_number)
    return bool(msg.sid)

def send_email_via_sendgrid(subject: str, html_body: str, plain_body: str = "") -> bool:
    if USE_MOCK:
        print(f"[MOCK EMAIL] subject={subject}\n{plain_body or html_body}\n")
        return True
    import sendgrid
    from sendgrid.helpers.mail import Mail
    sg = sendgrid.SendGridAPIClient(api_key=SENDGRID_API_KEY)
    mail = Mail(from_email=ALERT_EMAIL_FROM, to_emails=ALERT_EMAIL_TO,
                subject=subject, html_content=html_body)
    response = sg.send(mail)
    return response.status_code in (200, 202)
