# app/collectors/simulate.py
import random, json
from datetime import datetime
from app import create_app, db
from app.models import Source, Record
from app.collectors.normalizer import normalize_text

app = create_app()

SAMPLE_POSTS = [
    {
        "title": "New ransomware variant targeting banks",
        "source": "DarkForumX",
        "content": "P@ssw0rd dumpz for sale - includes 5k bank credentials.",
    },
    {
        "title": "Credentials leaked from university systems",
        "source": "LeakBase",
        "content": "Edu credz leaked by h@ck group Ghost!",
    },
]

def simulate_posts():
    with app.app_context():
        for post in SAMPLE_POSTS:
            src = Source.query.filter_by(name=post["source"]).first()
            if not src:
                src = Source(name=post["source"], url=f"local://{post['source']}")
                db.session.add(src)
                db.session.commit()

            rec = Record(
                title=post["title"],
                raw_json=json.dumps(post),
                clean_text=normalize_text(post["content"]),
                source_id=src.id,
                timestamp=datetime.utcnow(),
            )
            db.session.add(rec)
        db.session.commit()
        print(f"✅ Inserted {len(SAMPLE_POSTS)} synthetic posts.")

if __name__ == "__main__":
    simulate_posts()
