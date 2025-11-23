# app/collectors/synthetic_generator.py
import random
from datetime import datetime
from app import create_app, db
from app.models import Record
from faker import Faker

fake = Faker()

SOURCES = ["SyntheticForum", "DemoLeak", "DarkBlog"]

SAMPLE_TEXTS = [
    "Leaked credentials: john.doe(at)example(dot)com : p@ssw0rd123",
    "New dumpz posted with credz for banking portals",
    "User 'alpha' sold carder toolkit, contact alpha[at]mail[dot]com",
    "<p>Ransomware actors publish exfiltrate for ABC corp</p>",
    "DB dump: admin@example.com / password123"
]

def generate_one():
    title = random.choice(["Fetched from SyntheticSource", "Credentials leaked from university systems", "New ransomware variant targeting banks"])
    source_name = random.choice(SOURCES)
    text = random.choice(SAMPLE_TEXTS)
    rec = Record(
        title=title,
        raw_json=text,
        clean_text=None,
        timestamp=datetime.utcnow()
    )
    return rec

def run_synthetic(n=10):
    app = create_app()
    with app.app_context():
        created = 0
        for _ in range(n):
            r = generate_one()
            db.session.add(r)
            created += 1
        db.session.commit()
        print(f"✅ Inserted {created} synthetic records.")

if __name__ == "__main__":
    run_synthetic(20)
