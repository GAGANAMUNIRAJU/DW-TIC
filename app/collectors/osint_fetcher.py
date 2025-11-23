# app/collection/osint_fetcher.py
import aiohttp
import asyncio
import random
import json
from datetime import datetime

# --- Public OSINT APIs (safe & legal) ---
API_SOURCES = [
    "https://jsonplaceholder.typicode.com/posts",
    "https://jsonplaceholder.typicode.com/comments",
    "https://jsonplaceholder.typicode.com/users"
]

# --- Synthetic Dark Data Patterns (AI simulated) ---
SYNTHETIC_LEAKS = [
    "Credentials leaked from dark forum by anonymous hacker.",
    "Database dump posted on black market channel.",
    "Exposed user credentials found on breached website.",
    "Email-password combinations circulating on Telegram.",
    "Confidential files leaked through insider attack.",
    "Bank transaction data leaked online.",
    "Hackers selling stolen credentials from university.",
    "Corporate data breach exposes sensitive details.",
    "Leaked employee login found in open paste.",
    "Hacker claims to leak new ransomware victims’ data."
]


async def fetch_from_api(session, url):
    try:
        async with session.get(url, timeout=10) as resp:
            if resp.status == 200:
                data = await resp.json()
                return data
    except Exception as e:
        print(f"⚠️ Failed to fetch from {url}: {e}")
    return []


async def gather_osint_data():
    """Fetch safe OSINT-style content asynchronously."""
    async with aiohttp.ClientSession() as session:
        tasks = [fetch_from_api(session, url) for url in API_SOURCES]
        results = await asyncio.gather(*tasks)
        merged = []
        for r in results:
            if isinstance(r, list):
                merged.extend(r)
        print(f"✅ OSINT API data fetched: {len(merged)} records.")
        return merged


def create_osint_dataset(output_file="osint_dataset.json", num_synthetic=200):
    """Combine API + synthetic leak data."""
    loop = asyncio.get_event_loop()
    api_data = loop.run_until_complete(gather_osint_data())

    dataset = []

    # Parse JSONPlaceholder posts/comments into non-leak content
    for item in api_data:
        text = item.get("body") or item.get("title") or json.dumps(item)
        dataset.append({"text": text, "label": "non-leak"})

    # Add synthetic leak data
    for _ in range(num_synthetic):
        dataset.append({
            "text": random.choice(SYNTHETIC_LEAKS),
            "label": "leak"
        })

    # Shuffle dataset
    random.shuffle(dataset)
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2)

    print(f"✅ OSINT dataset created: {output_file} | Total: {len(dataset)} samples")
    return dataset


if __name__ == "__main__":
    create_osint_dataset()
