# scripts/ingest_demo.py
import asyncio
from app.collectors.async_fetcher import run_ingestion
from app.collectors.simulate import simulate_posts

if __name__ == "__main__":
    print("🌐 Starting Phase 3 ingestion demo...")
    asyncio.run(run_ingestion())
    simulate_posts()
    print("🎯 Phase 3 data ingestion completed successfully.")
