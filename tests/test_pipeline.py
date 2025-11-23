# tests/test_pipeline.py
import pytest
from app.detection.detector import detect_entities, classifier


def test_entity_detection_runs():
    """Ensure DarkBERT + regex + spaCy entity detector works properly."""
    sample_text = "User john_doe leaked password 12345 on darkweb forum. Contact: john@example.com"
    result = detect_entities(sample_text)

    # Should return a list of (type, value) tuples
    assert isinstance(result, list)
    assert all(isinstance(r, tuple) and len(r) == 2 for r in result)
    assert any("email" in r[0].lower() for r in result), "Email should be detected"
    assert any("password" in r[0].lower() for r in result), "Password should be detected"


def test_darkbert_classifier_prediction():
    """Ensure DarkBERT classifier loads and predicts correctly."""
    text = "Leaked credentials found for admin account."
    label, confidence = classifier.predict(text)

    assert label in ["leak", "non-leak"]
    assert 0.0 <= confidence <= 1.0
