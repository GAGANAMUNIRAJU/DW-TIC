# import_osint_to_records.py
import os
import json
from datetime import datetime
from app import create_app, db
from app.models import Record, Source

DATA_PATH = "osint_dataset.json"

def import_osint_records():
    app = create_app()
    with app.app_context():
        # Create or get Source entry
        source = Source.query.filter_by(name="OSINT Dataset").first()
        if not source:
            source = Source(
                name="OSINT Dataset",
                url="https://jsonplaceholder.typicode.com"
            )
            db.session.add(source)
            db.session.commit()
            print(f"✅ Created new Source entry with id={source.id}")

        if not os.path.exists(DATA_PATH):
            print("❌ File not found:", DATA_PATH)
            return

        with open(DATA_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)

        count = 0
        for item in data:
            text = item.get("text", "").strip()
            if len(text) < 10:
                continue

            record = Record(
                source_id=source.id,
                title=f"OSINT Record {count + 1}",
                clean_text=text,
                timestamp=datetime.utcnow(),  # ✅ correct datetime object
                label=item.get("label", None),
                confidence=None
            )

            db.session.add(record)
            count += 1

            if count % 100 == 0:
                db.session.commit()
                print(f"✅ {count} records inserted so far...")

        db.session.commit()
        print(f"🎯 Import complete! Total records added: {count}")

if __name__ == "__main__":
    import_osint_records()
