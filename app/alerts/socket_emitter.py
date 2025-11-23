# app/alerts/socket_emitter.py
import time
import threading
import os
from datetime import datetime
from py2neo import Graph as NeoGraph
from app import create_app, db, socketio
from app.models import Alert, Indicator, Source
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '../../config/.env'))

POLL_INTERVAL = float(os.getenv("ALERT_POLL_INTERVAL", 5.0))  # seconds
from flask_socketio import Namespace
# ... AlertsNamespace defined later in the file ...

# Register namespace if socketio exists
try:
    socketio.on_namespace(AlertsNamespace("/alerts"))
except Exception as e:
    print("Warning registering namespace:", e)

app = create_app()

# keep last seen id in memory
_last_alert_id = 0

# (optional) Neo4j connection for graph snapshots
_n4j = None
if os.getenv("NEO4J_URI"):
    try:
        _n4j = NeoGraph(os.getenv("NEO4J_URI"), auth=(os.getenv("NEO4J_USER"), os.getenv("NEO4J_PASSWORD")))
    except Exception:
        _n4j = None

def get_new_alerts():
    global _last_alert_id
    with app.app_context():
        q = Alert.query
        if _last_alert_id:
            q = q.filter(Alert.id > _last_alert_id)
        q = q.order_by(Alert.id.asc())
        res = q.all()
        if res:
            _last_alert_id = res[-1].id
        return res

def build_alert_payload(alert):
    indicator = Indicator.query.get(alert.indicator_id) if alert.indicator_id else None
    src = None
    if indicator and indicator.record_id:
        # try to find source through Record -> Source relationship
        try:
            rec = indicator.record
            src = Source.query.get(rec.source_id) if rec else None
        except Exception:
            src = None

    return {
        "id": alert.id,
        "message": alert.message or "No detailed message provided",
        "severity": alert.severity or "LOW",
        "timestamp": str(alert.timestamp or datetime.now().isoformat()),
        "indicator": indicator.value if indicator else "Unknown Indicator",
        "source": (src.name if src else "DarkWeb Monitor AI"),
}


def snapshot_graph(limit=200):
    if not _n4j:
        return {"nodes": [], "edges": []}
    q = "MATCH (a)-[r]->(b) RETURN a, type(r) as rel, b LIMIT $limit"
    result = _n4j.run(q, limit=limit)
    nodes = {}
    edges = []
    for rec in result:
        a = rec["a"]
        b = rec["b"]
        rel = rec["rel"]
        a_id = f"{list(a.labels)[0]}_{a.identity}"
        b_id = f"{list(b.labels)[0]}_{b.identity}"
        # use .get since py2neo Node acts like a mapping
        a_name = a.get("name") or f"{list(a.labels)[0]}_{a.identity}"
        b_name = b.get("name") or f"{list(b.labels)[0]}_{b.identity}"
        if a_id not in nodes:
            nodes[a_id] = {"id": a_id, "label": a_name, "type": list(a.labels)[0] if a.labels else "Node"}
        if b_id not in nodes:
            nodes[b_id] = {"id": b_id, "label": b_name, "type": list(b.labels)[0] if b.labels else "Node"}
        edges.append({"source": a_id, "target": b_id, "rel": rel})
    payload = {"nodes": list(nodes.values()), "edges": edges}
    # debug log
    print(f"📡 Graph snapshot prepared with {len(payload['nodes'])} nodes and {len(payload['edges'])} edges.")
    return payload

def emitter_loop():
    """Background thread that polls database for alerts."""
    print(f"▶️ Alert emitter started (poll interval: {POLL_INTERVAL}s)")
    sent_snapshot = False

    while True:
        try:
            with app.app_context():
                # send graph snapshot every time (not just once)
                if _n4j:
                    try:
                        payload = snapshot_graph(limit=200)
                        socketio.emit("graph_snapshot", payload, namespace="/alerts")
                        if not sent_snapshot:
                            print(f"📡 Initial graph snapshot sent with {len(payload['nodes'])} nodes and {len(payload['edges'])} edges.")
                            sent_snapshot = True
                    except Exception as e:
                        print("Graph snapshot error:", e)

                new_alerts = get_new_alerts()
                if new_alerts:
                    for a in new_alerts:
                        if str(a.severity).upper() == "HIGH":
                            payload = build_alert_payload(a)
                            socketio.emit("new_alert", payload, namespace="/alerts")

            time.sleep(POLL_INTERVAL)
        except Exception as e:
            print("Emitter error:", e)
            time.sleep(POLL_INTERVAL)

def start_background_emitter():
    t = threading.Thread(target=emitter_loop, daemon=True)
    t.start()
    return t
from flask_socketio import Namespace, emit

class AlertsNamespace(Namespace):
    def on_connect(self):
        print("⚡ Client connected to /alerts namespace")
        try:
            payload = snapshot_graph(limit=200)
            emit("graph_snapshot", payload, namespace="/alerts")
            print("📦 Graph snapshot payload size:", len(payload.get("nodes", [])), "nodes,", len(payload.get("edges", [])), "edges")

        except Exception as e:
            print("❌ Error during graph snapshot emit:", e)

    def on_disconnect(self):
        print("❌ Client disconnected from /alerts namespace")

    def on_ping_test(self, data):
        print("✅ Ping test received:", data)
