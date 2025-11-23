# app/socket_events.py
from flask_socketio import Namespace, emit
from app import socketio

class AlertsNamespace(Namespace):
    """Handles real-time alert broadcasting to dashboard clients."""

    def on_connect(self):
        print("⚡ Client connected to /alerts namespace")
        emit("init", {"message": "Connected to alert stream"})

    def on_disconnect(self):
        print("❌ Client disconnected from /alerts namespace")

    def on_message(self, data):
        print(f"📩 Message received: {data}")
        emit("response", {"echo": data})

# Register namespace safely
try:
    socketio.on_namespace(AlertsNamespace("/alerts"))
except Exception as e:
    print("⚠️ Warning registering namespace:", e)
