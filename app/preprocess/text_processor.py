# app/preprocess/text_processor.py
import re
import spacy
from tqdm import tqdm
from app import create_app, db
from app.models import Record

# Load spaCy model
nlp = spacy.load("en_core_web_sm")

# Dark-web term replacements
SLANG_MAP = {
    "credz": "credentials",
    "dumpz": "dump",
    "carder": "card",
    "hackz": "hack",
    "pwnd": "compromised",
    "0day": "zero-day",
    "leakz": "leak",
}


class TextProcessor:
    """Handles deep text cleaning, tokenization & lemmatization."""

    def __init__(self):
        self.stopwords = nlp.Defaults.stop_words

    def normalize(self, text: str) -> str:
        """Lowercase, replace slang, and remove noise."""
        text = text.lower()
        for slang, repl in SLANG_MAP.items():
            text = text.replace(slang, repl)
        text = re.sub(r"[^a-z0-9@._\- ]+", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def lemmatize(self, text: str) -> str:
        """Lemmatize and remove stopwords."""
        doc = nlp(text)
        tokens = [t.lemma_ for t in doc if t.is_alpha and t.lemma_ not in self.stopwords]
        return " ".join(tokens)

    def process_record(self, record: Record):
        clean = self.normalize(record.clean_text or "")
        lemma = self.lemmatize(clean)
        record.clean_text = lemma
        db.session.add(record)

    def process_all(self):
        """Run cleaning on all records in DB."""
        app = create_app()
        with app.app_context():
            records = Record.query.all()
            print(f"🧹 Processing {len(records)} records...")

            for rec in tqdm(records, desc="Preprocessing Records"):
                self.process_record(rec)

            db.session.commit()
            print("✅ All records preprocessed successfully.")


if __name__ == "__main__":
    tp = TextProcessor()
    tp.process_all()
