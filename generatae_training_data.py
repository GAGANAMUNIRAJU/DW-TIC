# generate_training_data.py
import os
import random
import pandas as pd
from app import create_app, db
from app.models import Record, Indicator

app = create_app()
output_csv = "training_data.csv"

# Synthetic leak examples (AI & darkweb realistic)
SYNTHETIC_LEAKS = [
    "User credentials leaked on dark web forum.",
    "Password dump shared by hacker group.",
    "Email addresses exposed in data breach.",
    "Sensitive company files leaked on Telegram.",
    "Database credentials found on hacker site.",
    "Hackers selling password database on dark web.",
    "Confidential employee data leaked publicly.",
    "Credit card info found posted on dark forum.",
    "Leaked credentials traded on black market.",
    "Ransomware group published stolen database.",
    "Bank customer records leaked to hacker community.",
    "Private emails from corporation exposed online.",
    "Data breach exposes usernames and passwords.",
    "Leaked security logs reveal internal systems.",
    "Hacker leaked university credentials online.",
    "Leaked password list shared by cybercriminals.",
    "Personal data of employees found on breach site.",
    "Login credentials dumped from compromised database.",
    "Leaked API keys posted on hacking forum.",
    "Leaked SSH credentials exposed publicly."
]

# Normal (non-leak) examples (regular, harmless text)
SYNTHETIC_NON_LEAKS = [
    "New movie released in theatres this weekend.",
    "Weather forecast predicts heavy rain in Bengaluru.",
    "The company launched a new mobile application.",
    "Sports championship final held yesterday.",
    "College hosted annual cultural festival.",
    "Technology summit announced for developers.",
    "Government released new digital ID policy.",
    "Students completed AI mini projects in lab.",
    "Public holiday declared by education department.",
    "Stock market shows steady growth this week.",
    "Traffic updates shared by Bengaluru Police.",
    "Educational webinar organized by professors.",
    "Local startup introduces AI chatbot product.",
    "Public transport to remain open on holidays.",
    "Tourist spots in Pondicherry reopen for visitors.",
    "New EV car model launched by major company.",
    "College seminar focuses on data privacy awareness.",
    "Cricket tournament winners announced today.",
    "Community blood donation drive launched.",
    "University announces internship opportunities for students."
]


def generate_dataset():
    with app.app_context():
        records = Record.query.all()
        indicators = Indicator.query.all()
        data = []

        # Extract from real DB records
        for rec in records:
            text = getattr(rec, "clean_text", None)
            if not text or not isinstance(text, str) or len(text.strip()) < 10:
                continue
            related_inds = [ind for ind in indicators if ind.record_id == rec.id]
            label = "leak" if related_inds else "non-leak"
            data.append({"text": text.strip(), "label": label})

        # Add 500 synthetic examples (250 leak + 250 non-leak)
        for _ in range(250):
            data.append({"text": random.choice(SYNTHETIC_LEAKS), "label": "leak"})
            data.append({"text": random.choice(SYNTHETIC_NON_LEAKS), "label": "non-leak"})

        # Create DataFrame
        df = pd.DataFrame(data)
        df.drop_duplicates(subset=["text"], inplace=True)
        df = df.sample(frac=1).reset_index(drop=True)

        # Save CSV
        df.to_csv(output_csv, index=False)
        leaks = (df["label"] == "leak").sum()
        non_leaks = (df["label"] == "non-leak").sum()

        print(f"✅ Training dataset created: {output_csv}")
        print(f"📊 Total samples: {len(df)} | Leaks: {leaks} | Non-leaks: {non_leaks}")

if __name__ == "__main__":
    generate_dataset()
