# app/risk/labeller.py
from app import create_app, db
from app.models import Indicator, Record
from app.risk.feature_extractor import simple_text_features
from datetime import datetime

app = create_app()

def weak_label():
    with app.app_context():
        changed = 0
        for ind in Indicator.query.options().all():
            # Skip if already labeled
            if hasattr(ind, "risk_label") and ind.risk_label is not None:
                continue

            rec = ind.record
            t = (rec.clean_text or "").lower()
            score = 0
            if "ransom" in t or "leak" in t or "dump" in t or "password" in t:
                score += 1
            if ind.type and ind.type.lower() in ("email", "password", "creditcard"):
                score += 1
            if len(ind.value or "") < 5:
                score += 1

            # heuristic threshold
            ind.risk_label = 1 if score >= 2 else 0
            db.session.add(ind)
            changed += 1
        db.session.commit()
        print(f"✅ Applied weak labels to {changed} indicators.")

if __name__ == "__main__":
    weak_label()
