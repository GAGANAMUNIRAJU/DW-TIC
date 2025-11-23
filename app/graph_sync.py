# app/graph_sync.py
import datetime
import os
from dotenv import load_dotenv
from py2neo import Graph, Node, Relationship
from app import db, create_app
from app.models import Source, Record, Indicator, Alert, Actor

# ✅ Step 1: Load environment variables correctly
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOTENV_PATH = os.path.join(BASE_DIR, '..', 'config', '.env')
load_dotenv(DOTENV_PATH)

# ✅ Step 2: Initialize Flask app and DB context
app = create_app()

def get_graph():
    """Establish and return a Neo4j Graph connection"""
    uri = os.getenv("NEO4J_URI")
    user = os.getenv("NEO4J_USER")
    password = os.getenv("NEO4J_PASSWORD")

    if not all([uri, user, password]):
        raise ValueError("❌ Missing Neo4j credentials in .env file")

    print(f"🧩 Connecting to {uri} as {user}/{'*' * len(password)}")
    return Graph(uri, auth=(user, password))


def sync_to_neo4j():
    """Sync SQLAlchemy data from SQLite into Neo4j"""
    graph = get_graph()

    # Clear old graph nodes
    print("🧹 Clearing existing Neo4j graph...")
    graph.run("MATCH (n) DETACH DELETE n")
    print("✅ Old graph cleared successfully.")

    with app.app_context():
        print("🔄 Syncing SQL data into Neo4j...")

        # --- Sources ---
        for src in Source.query.all():
            src_node = Node("Source", name=src.name, url=src.url)
            graph.merge(src_node, "Source", "name")

        # --- Records ---
        for rec in Record.query.all():
            rec_node = Node("Record", title=rec.title or "Untitled")
            graph.merge(rec_node, "Record", "title")

            if rec.source:
                src_node = Node("Source", name=rec.source.name)
                graph.merge(src_node, "Source", "name")
                graph.merge(Relationship(src_node, "HAS_RECORD", rec_node))

        # --- Indicators ---
        for ind in Indicator.query.all():
            ind_node = Node("Indicator", type=ind.type, value=ind.value)
            graph.merge(ind_node, "Indicator", "value")

            if ind.record:
                rec_node = Node("Record", title=ind.record.title or "Untitled")
                graph.merge(rec_node, "Record", "title")
                graph.merge(Relationship(rec_node, "CONTAINS", ind_node))

        # --- Alerts ---
        for alert in Alert.query.all():
            alert_node = Node("Alert", severity=alert.severity, message=alert.message)
            graph.merge(alert_node, "Alert", "message")

            if alert.indicator:
                ind_node = Node("Indicator", value=alert.indicator.value)
                graph.merge(ind_node, "Indicator", "value")
                graph.merge(Relationship(ind_node, "TRIGGERED_ALERT", alert_node))

        # --- Actors (Optional) ---
        for actor in Actor.query.all():
            actor_node = Node("Actor", name=actor.name, role=actor.role)
            graph.merge(actor_node, "Actor", "name")

        print("✅ SQL → Neo4j Graph sync completed successfully!")


# ✅ Step 3: Entry point
if __name__ == "__main__":
    print("🌐 Starting Graph Sync...")
    try:
        sync_to_neo4j()
        print("🎯 Done.")
    except Exception as e:
        print(f"❌ Graph sync failed: {e}")
