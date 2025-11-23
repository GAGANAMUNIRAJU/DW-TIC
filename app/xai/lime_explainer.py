# app/xai/lime_explainer.py
from lime.lime_text import LimeTextExplainer
import numpy as np
from app.xai.shap_explainer import _predict_proba, get_classifier

def explain_lime(text: str, top_k: int = 20):
    """Return tokens + weights from LIME"""
    classifier = get_classifier()
    explainer = LimeTextExplainer(class_names=["non-leak", "leak"])
    # LIME expects a function mapping list[str] -> probability array NxC
    f = lambda x: _predict_proba(list(x))
    exp = explainer.explain_instance(text, f, num_features=top_k, labels=(1,))
    # get weights for label=1 (leak)
    weights = exp.as_list(label=1)
    # weights is list of (token, weight) tuples
    tokens, vals = zip(*weights) if weights else ([], [])
    pred_proba = float(_predict_proba([text])[0, 1])
    label = "leak" if pred_proba >= 0.5 else "non-leak"
    return {
        "tokens": list(tokens),
        "values": [float(v) for v in vals],
        "prediction": {"label": label, "score": pred_proba},
    }
