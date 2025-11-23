# app/risk/scorer.py
import os, joblib, numpy as np
from app import create_app, db
from app.models import Indicator, Alert
from app.risk.feature_extractor import build_indicator_features
from py2neo import Graph
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "../config/.env"))
NEO_URI = os.getenv("NEO4J_URI")
NEO_USER = os.getenv("NEO4J_USER")
NEO_PASS = os.getenv("NEO4J_PASSWORD")

MODEL_PATH = os.path.join(os.path.dirname(__file__), "risk_model.pkl")
app = create_app()
graph = Graph(NEO_URI, auth=(NEO_USER, NEO_PASS)) if NEO_URI else None


def load_model():
    """Load the saved ML risk model."""
    if not os.path.exists(MODEL_PATH):
        raise RuntimeError("⚠️ Risk model not found; run trainer first.")
    d = joblib.load(MODEL_PATH)
    return d["model"], d["columns"]


def extract_features_for_indicator(ind_obj, columns):
    """Extract features and align with model columns."""
    feats, _ = build_indicator_features(ind_obj)
    row = [feats.get(col, 0) for col in columns]
    return np.array(row).reshape(1, -1)


def describe_context(indicator_type, value):
    """Map indicator type/value to human-readable risk context."""
    t = (indicator_type or "").lower()
    v = (value or "").lower()

    if "email" in t or "email" in v:
        return "Possible Email Exposure"
    elif "password" in t or "pass" in v:
        return "Password Leak Detected"
    elif "domain" in t or "site" in v:
        return "Compromised Website"
    elif "actor" in t or "user" in v:
        return "Suspicious Actor Activity"
    elif "forum" in t or "dark" in v:
        return "Leak Discussed in Dark Forum"
    elif "dataset" in t or "dump" in v:
        return "Sensitive Dataset Leak"
    else:
        return "General Data Leak"


def score_and_persist():
    """Score each indicator and store as alert with readable message."""
    model, columns = load_model()
    with app.app_context():
        indicators = Indicator.query.all()
        print(f"⚙️ Scoring {len(indicators)} indicators...")

        for ind in indicators:
            try:
                X = extract_features_for_indicator(ind, columns)

                # Predict risk score
                if hasattr(model, "predict_proba"):
                    prob = float(model.predict_proba(X)[:, 1][0])
                else:
                    prob = float(model.predict(X)[0])

                # Assign risk class
                risk_class = (
                    "HIGH" if prob >= 0.7 else
                    "MEDIUM" if prob >= 0.4 else
                    "LOW"
                )

                # Build human-readable message
                context = describe_context(ind.type, ind.value)
                message = f"{context} (Risk score: {prob:.2f})"

                # Save or update Alert
                alert = Alert.query.filter_by(indicator_id=ind.id).first()
                if not alert:
                    alert = Alert(
                        indicator_id=ind.id,
                        severity=risk_class,
                        message=message
                    )
                    db.session.add(alert)
                else:
                    alert.severity = risk_class
                    alert.message = message
                alert.context = context
                db.session.commit()

                # Update in Neo4j as well
                if graph:
                    try:
                        graph.run("""
                            MATCH (i:Indicator {value:$v})
                            SET i.risk_score=$s, i.risk_class=$c, i.context=$ctx
                        """, v=ind.value, s=prob, c=risk_class, ctx=context)
                    except Exception as e:
                        print("Neo4j update skipped:", e)

                print(f"✅ Indicator {ind.id} → {risk_class} ({prob:.2f}) → {context}")

            except Exception as e:
                print("❌ Error scoring indicator", ind.id, e)


if __name__ == "__main__":
    score_and_persist()
