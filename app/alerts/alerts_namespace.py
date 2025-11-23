# app/alerts/alerts_namespace.py
from phase4.notifiers import send_sms_via_twilio
import os
from datetime import datetime, timezone

from app import socketio
def broadcast_alert(alert_data):
    """Emit alert to SocketIO and notify via Twilio + SendGrid."""
    try:
        socketio.emit("new_alert", alert_data, namespace="/alerts")
        print(f"📢 Live alert broadcasted: {alert_data}")
    except Exception as e:
        print(f"⚠️ SocketIO emit failed: {e}")

    # If high severity, send SMS + Email
    if alert_data.get("severity", "").upper() == "HIGH":
        msg = f"🚨 DW-TIC HIGH ALERT: {alert_data.get('message', '')} (Source: {alert_data.get('source', '')})"
        send_sms_via_twilio(os.getenv("ALERT_SMS_TO", "+919845292951"), msg)
        print(f"📱 SMS notification sent for high severity alert."  )