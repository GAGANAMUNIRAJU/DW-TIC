# run.py
from app import create_app, socketio
from app.alerts import start_background_emitter
from app.alerts.socket_emitter import AlertsNamespace  # ✅ Important

app = create_app()
socketio.on_namespace(AlertsNamespace("/alerts"))  # ✅ Register namespace
start_background_emitter()

if __name__ == "__main__":
    print("🚀 Flask-SocketIO server starting on http://127.0.0.1:5000")
    socketio.run(app, host="127.0.0.1", port=5000, debug=True)
