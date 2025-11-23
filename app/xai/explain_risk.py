# app/xai/explain_risk.py
import shap
import joblib
import numpy as np
import matplotlib.pyplot as plt
import os

MODEL_PATH = "models/risk_model.pkl"

def explain_risk(input_features, feature_names):
    """Generate SHAP explanation for a single prediction."""
    model = joblib.load(MODEL_PATH)
    explainer = shap.Explainer(model)
    shap_values = explainer(input_features)

    # --- Visual summary ---
    shap.summary_plot(shap_values, input_features, feature_names=feature_names, show=False)
    out_path = os.path.join("static", "xai_summary.png")
    plt.savefig(out_path, bbox_inches="tight")
    plt.close()
    return out_path
