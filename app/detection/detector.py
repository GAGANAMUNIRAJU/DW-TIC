import re
import spacy
from tqdm import tqdm
from datetime import datetime
from app import create_app, db
from app.models import Record, Indicator, Alert
from app.detection.darkbert_model import DarkBERTClassifier
from app.alerts.alerts_namespace import broadcast_alert  # ✅ Import auto alert sender

app = create_app()
nlp = spacy.load("en_core_web_sm")
classifier = DarkBERTClassifier(model_name="trained_darkbert_model_balanced")

# Regex patterns for sensitive info
SENSITIVE_PATTERNS = {
    "email": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-z]{2,}",
    "password": r"(?=.*\d)(?=.*[a-zA-Z]).{6,}",
    "domain": r"https?://[^\s]+",
}


def detect_entities(text: str):
    """Detect entities using regex + spaCy NER."""
    entities = []

    # Regex-based detection
    for etype, pattern in SENSITIVE_PATTERNS.items():
        matches = re.findall(pattern, text)
        for match in matches:
            entities.append((etype.upper(), match))

    # spaCy-based detection
    doc = nlp(text)
    for ent in doc.ents:
        entities.append((ent.label_.upper(), ent.text))

    return entities


def analyze_records():
    """Run DarkBERT leak classification + entity detection on all records."""
    with app.app_context():
        records = Record.query.all()
        print(f"🔍 Analyzing {len(records)} records for leaks and entities...")

        for rec in tqdm(records, desc="Entity Detection"):
            text = rec.clean_text or ""
            if not text.strip():
                continue

            # Step 1: Predict leak type using DarkBERT
            label, conf = classifier.predict(text[:512])
            rec.label = label
            rec.confidence = conf

            # Step 2: Detect sensitive entities
            entities = detect_entities(text)
            if isinstance(entities, dict):
                entities = entities.get("entities", [])
            elif not isinstance(entities, list):
                entities = []

            for item in entities:
                try:
                    if isinstance(item, (list, tuple)) and len(item) >= 2:
                        etype, value = item[:2]

                        # Save detected entity to DB
                        ind = Indicator(type=etype, value=value, record_id=rec.id)
                        db.session.add(ind)
                        db.session.flush()

                        # Step 3️⃣ Auto alert trigger for high-risk entities
                        severity = (
                            "HIGH"
                            if etype in ["EMAIL", "PASSWORD", "CREDIT_CARD"]
                            else "MEDIUM"
                        )

                        message = f"{etype} leak detected: {value}"
                        alert = Alert(
                            indicator_id=ind.id,
                            severity=severity,
                            message=message,
                        )
                        db.session.add(alert)

                        # 🧠 Auto-notify in real time
                        broadcast_alert(
                            {
                                "severity": severity,
                                "message": message,
                                "source": rec.title or "Unknown Source",
                                "timestamp": datetime.now().isoformat(),
                            }
                        )
                        print(f"🚨 Alert triggered for {etype}: {value}")

                except Exception as e:
                    print(f"⚠️ Skipping entity due to error: {e}")

        db.session.commit()
        print("✅ Entity detection, classification & alerting complete!")


if __name__ == "__main__":
    analyze_records()
