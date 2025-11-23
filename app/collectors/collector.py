# app/collectors/collector.py
import asyncio
import aiohttp
import os
from datetime import datetime
from app import create_app, db
from app.models import Record, Source
from app.collectors.normalizer import TextNormalizer
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '../../config/.env'))

normalizer = TextNormalizer()

# Example external endpoints (placeholders). Replace with real OSINT endpoints or mocks.
FETCH_ENDPOINTS = [
    "https://httpbin.org/anything?source=hibp",
    "https://httpbin.org/anything?source=intelx"
]

async def fetch_one(session, url):
    async with session.get(url, timeout=15) as resp:
        j = await resp.json()
        # httpbin returns 'data' in j['data'] or j['json'] – for demo, we craft text
        title = f"Fetched from {j.get('args', {}).get('source','external')}"
        raw_json= j.get('data') or j.get('json') or "simulated result: user@example.com p@ssw0rd"
        return {"title": title, "raw_text": str(raw_text)}

async def fetch_all():
    async with aiohttp.ClientSession() as session:
        tasks = [fetch_one(session, u) for u in FETCH_ENDPOINTS]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return results

def persist_record(title, raw_text, source_name="ExternalAPI"):
    app = create_app()
    with app.app_context():
        clean = normalizer.normalize(raw_text)
        # Ensure Source exists
        src = Source.query.filter_by(name=source_name).first()
        if not src:
            src = Source(name=source_name)
            db.session.add(src)
            db.session.flush()
        r = Record(title=title, raw_text=raw_text, clean_text=clean, source_id=src.id, fetched_at=datetime.utcnow())
        db.session.add(r)
        db.session.commit()
        print(f"Saved record id={r.id} title={title}")
        return r

def run_collector(simulate=False):
    if simulate:
        # quick synthetic seeding
        from app.collectors.synthetic_generator import run_synthetic
        run_synthetic(20)
        return

    loop = asyncio.get_event_loop()
    results = loop.run_until_complete(fetch_all())
    for r in results:
        if isinstance(r, Exception):
            print("Fetch error:", r)
            continue
        persist_record(r["title"], r["raw_text"], source_name="ExternalAPI")

if __name__ == "__main__":
    # Use simulate=True when you don't have real APIs
    run_collector(simulate=True)
