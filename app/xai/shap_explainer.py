

# app/xai/shap_explainer.py
import numpy as np
import shap
import os
from typing import List, Dict

# reuse your classifier / tokenizer
from app.detection.darkbert_model import DarkBERTClassifier

# instantiate (singleton)
_cls = None
def get_classifier():
    global _cls
    if _cls is None:
        _cls = DarkBERTClassifier()   # uses same default model_name as you already have
    return _cls

def _predict_proba(texts: List[str]) -> np.ndarray:
    """
    Return Nx2 array of probabilities [non-leak, leak] for each text.
    """
    classifier = get_classifier()
    # classifier.predict returns label, confidence for single text.
    # For batch we tokenize + run model directly for speed.
    tok = classifier.tokenizer(texts, return_tensors="pt", padding=True, truncation=True)
    tok = {k: v.to(classifier.device) for k, v in tok.items()}
    with __import__("torch").no_grad():
        out = classifier.model(**tok).logits
        probs = __import__("torch").nn.functional.softmax(out, dim=-1).cpu().numpy()
    return probs  # shape (N, 2)

def explain_shap(text: str, top_k: int = 20) -> Dict:
    """
    Compute SHAP values for the input text.
    Returns { tokens: [...], values: [...], base_value: float, prediction: {label, score} }.
    NOTE: SHAP can be slow first run (builds masker / background).
    """
    classifier = get_classifier()
    # Build a text masker using the tokenizer (works reasonably for text)
    masker = shap.maskers.Text(tokenizer=classifier.tokenizer)
    # shap.Explainer will call our prediction function which accepts list[str]
    explainer = shap.Explainer(lambda x: _predict_proba(list(x))[:, 1], masker)
    # compute explanation (this returns token-level attribution)
    shap_values = explainer([text])
    # shap_values.data is list of tokens, shap_values.values is array
    tokens = list(shap_values.data[0])
    values = list(shap_values.values[0])
    pred_proba = float(_predict_proba([text])[0, 1])
    label = "leak" if pred_proba >= 0.5 else "non-leak"
    # take top_k by absolute importance
    idxs = sorted(range(len(values)), key=lambda i: abs(values[i]), reverse=True)[:top_k]
    result = {
        "tokens": [tokens[i] for i in idxs],
        "values": [float(values[i]) for i in idxs],
        "base_value": float(shap_values.base_values[0]),
        "prediction": {"label": label, "score": pred_proba},
    }
    return result
