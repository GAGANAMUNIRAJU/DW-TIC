# app/risk/feature_extractor.py
from app import create_app, db
from app.models import Indicator, Record, Actor, Alert, Source
from datetime import datetime
import pandas as pd
import math
import re
from sqlalchemy.orm import joinedload

app = create_app()

def safe_getattr(obj, attr, default=None):
    return getattr(obj, attr) if obj is not None and hasattr(obj, attr) else default

def simple_text_features(text: str):
    if not text:
        return {"len": 0, "num_digits": 0, "num_at": 0, "num_urls": 0, "num_words": 0}
    num_digits = sum(c.isdigit() for c in text)
    num_at = text.count("@")
    num_urls = len(re.findall(r"https?://", text))
    words = text.split()
    return {
        "len": len(text),
        "num_digits": num_digits,
        "num_at": num_at,
        "num_urls": num_urls,
        "num_words": len(words),
    }

def build_indicator_features(indicator_obj):
    # Build a small feature dict for a single Indicator object
    rec = safe_getattr(indicator_obj, "record", None)
    src = safe_getattr(rec, "source", None)
    features = {}

    # Indicator core
    features["indicator_type"] = safe_getattr(indicator_obj, "type", "unknown")
    features["indicator_value_len"] = len(safe_getattr(indicator_obj, "value", "") or "")

    # Text features from record
    clean_text = safe_getattr(rec, "clean_text", "") or ""
    tf = simple_text_features(clean_text)
    features.update({f"rec_{k}": v for k, v in tf.items()})

    # Frequency features
    # how many other indicators share this value
    q = Indicator.query.filter_by(value=safe_getattr(indicator_obj, "value", None))
    try:
        features["same_value_count"] = q.count()
    except Exception:
        features["same_value_count"] = 1

    # source credibility (placeholder if you add a trust score field later)
    features["source_name_len"] = len(safe_getattr(src, "name", "") or "")

    # time since record creation (if timestamp exists)
    rec_ts = safe_getattr(rec, "timestamp", None)
    if rec_ts:
        delta = datetime.utcnow() - rec_ts
        features["age_days"] = delta.days
    else:
        features["age_days"] = 9999

    # label placeholder (if the indicator has a label column)
    label = None
    if hasattr(indicator_obj, "risk_label"):
        label = indicator_obj.risk_label
    # return features + label
    return features, label

def build_dataset(limit=None):
    """Return a pandas DataFrame for training and scoring."""
    rows = []
    with app.app_context():
        query = Indicator.query.options(
            joinedload(Indicator.record).joinedload(Record.source)
        )
        if limit:
            query = query.limit(limit)
        for ind in query.all():
            features, label = build_indicator_features(ind)
            features["id"] = ind.id
            features["indicator_value"] = safe_getattr(ind, "value", "")
            features["label"] = label
            rows.append(features)
    df = pd.DataFrame(rows)
    # One-hot/encode indicator_type simply:
    if not df.empty:
        df = pd.get_dummies(df, columns=["indicator_type"], dummy_na=True)
    return df
