# app/risk/trainer.py
import os, joblib
from app.risk.feature_extractor import build_dataset
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score
import lightgbm as lgb
import numpy as np

MODEL_PATH = os.path.join(os.path.dirname(__file__), "risk_model.pkl")

def train_and_save(model_path=MODEL_PATH):
    df = build_dataset()
    if df.empty or "label" not in df.columns or df["label"].isnull().all():
        raise RuntimeError("No labeled data found. Add `risk_label` to Indicators or use the labeller to synthesize labels.")

    # drop id and raw text columns
    X = df.drop(columns=["id", "indicator_value", "label"], errors="ignore").fillna(0)
    y = df["label"].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y if len(np.unique(y))>1 else None, random_state=42)

    lgb_train = lgb.Dataset(X_train, label=y_train)
    lgb_eval = lgb.Dataset(X_test, label=y_test, reference=lgb_train)

    params = {
        "objective": "binary",
        "metric": ["auc", "binary_logloss"],
        "verbosity": -1,
        "boosting_type": "gbdt",
        "seed": 42,
    }
    gbm = lgb.train(
    params,
    lgb_train,
    valid_sets=[lgb_train, lgb_eval],
    num_boost_round=500,
    callbacks=[
        lgb.early_stopping(stopping_rounds=30),
        lgb.log_evaluation(period=50),
    ],
)
    import joblib
# after gbm trained:
    model_path = os.path.join(os.path.dirname(__file__), "models", "risk_model.pkl")
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    joblib.dump(gbm, model_path)
    print("✅ Saved risk model to", model_path)


    preds = gbm.predict(X_test)
    pred_labels = (preds >= 0.5).astype(int)
    print("Classification report:\n", classification_report(y_test, pred_labels))
    try:
        print("AUC:", roc_auc_score(y_test, preds))
    except Exception:
        pass

    joblib.dump({"model": gbm, "columns": X.columns.tolist()}, model_path)
    print(f"✅ Model saved to {model_path}")

if __name__ == "__main__":
    train_and_save()
