# app/collectors/async_fetcher.py
import aiohttp, asyncio, os, json
from datetime import datetime
from dotenv import load_dotenv
from app import create_app, db
from app.models import Source, Record
from app.collectors.normalizer import normalize_text

load_dotenv(os.path.join(os.path.dirname(__file__), "../../config/.env"))
app = create_app()

async def fetch(session, url):
    try:
        async with session.get(url, timeout=20) as resp:
            text = await resp.text()
            return {"url": url, "text": text}
    except Exception as e:
        return {"url": url, "error": str(e)}

async def fetch_all(urls):
    async with aiohttp.ClientSession() as session:
        tasks = [fetch(session, u) for u in urls]
        return await asyncio.gather(*tasks)

def save_to_db(source_name, content):
    """Save normalized text into SQLite DB."""
    with app.app_context():
        src = Source.query.filter_by(name=source_name).first()
        if not src:
            src = Source(name=source_name, url=f"local://{source_name}")
            db.session.add(src)
            db.session.commit()

        rec = Record(
            title=f"Fetched from {source_name}",
            raw_json=content,
            clean_text=normalize_text(content),
            source_id=src.id,
            timestamp=datetime.utcnow(),
        )
        db.session.add(rec)
        db.session.commit()

async def run_ingestion():
    urls = [
        "https://raw.githubusercontent.com/public-apis/public-apis/master/README.md",
        "https://example.com",
    ]
    results = await fetch_all(urls)
    for r in results:
        if "text" in r:
            save_to_db("SyntheticSource", r["text"])
        else:
            print(f"❌ Error: {r['url']} - {r.get('error')}")

if __name__ == "__main__":
    asyncio.run(run_ingestion())
    print("✅ Data ingestion completed.")
