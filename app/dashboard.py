# app/dashboard.py
from flask import Blueprint, render_template, jsonify
from app.models import Alert
from app import db
from datetime import datetime
from py2neo import Graph as NeoGraph
import os
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '../config/.env'))

bp = Blueprint('dashboard', __name__, template_folder='templates')

@bp.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')
@bp.route('/')
def home():
    from flask import redirect, url_for
    return redirect(url_for('dashboard.dashboard'))

@bp.route("/api/alerts")
def api_alerts():
    """Return ALL alerts for chart generation."""
    alerts = Alert.query.order_by(Alert.id.desc()).all()
    data = []
    for a in alerts:
        data.append({
            "id": a.id,
            "severity": a.severity or "LOW",
            "message": a.message or "No message available",
            "source": getattr(a, "source", "DarkWeb Monitor AI"),
            "timestamp": str(a.timestamp or ""),
        })
    return jsonify(data)

@bp.route('/api/graph')
def api_graph():
    if not os.getenv("NEO4J_URI"):
        return jsonify({"nodes": [], "edges": []})
    g = NeoGraph(os.getenv("NEO4J_URI"), auth=(os.getenv("NEO4J_USER"), os.getenv("NEO4J_PASSWORD")))
    q = "MATCH (a)-[r]->(b) RETURN a, type(r) as rel, b LIMIT 200"
    res = g.run(q)
    nodes = {}
    edges = []
    for rec in res:
        a = rec['a']; b = rec['b']; rel = rec['rel']
        a_id = f"{a.__class__.__name__}_{a.identity}"
        b_id = f"{b.__class__.__name__}_{b.identity}"
        if a_id not in nodes:
            nodes[a_id] = {"id": a_id, "label": a.get('name') or a.__class__.__name__}
        if b_id not in nodes:
            nodes[b_id] = {"id": b_id, "label": b.get('name') or b.__class__.__name__}
        edges.append({"source": a_id, "target": b_id, "rel": rel})
    return jsonify({"nodes": list(nodes.values()), "edges": edges})
