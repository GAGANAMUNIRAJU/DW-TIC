# train_model_balance_fixed.py
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from transformers import AutoTokenizer, AutoModelForSequenceClassification, Trainer, TrainingArguments
import torch
import numpy as np
from torch import nn

MODEL_NAME = "distilbert-base-uncased"
DATA_PATH = "training_data.csv"
OUTPUT_DIR = "trained_darkbert_model_balanced"

# Load dataset
df = pd.read_csv(DATA_PATH)
df = df.dropna(subset=["text", "label"])
df["label_id"] = df["label"].map({"non-leak": 0, "leak": 1})

# 🧩 Balance the dataset
leak_df = df[df["label_id"] == 1]
non_leak_df = df[df["label_id"] == 0]

if len(leak_df) < len(non_leak_df):
    leak_df = leak_df.sample(n=len(non_leak_df), replace=True, random_state=42)
elif len(non_leak_df) < len(leak_df):
    non_leak_df = non_leak_df.sample(n=len(leak_df), replace=True, random_state=42)

df_balanced = pd.concat([leak_df, non_leak_df]).sample(frac=1, random_state=42)
print(f"✅ Balanced dataset created: {len(df_balanced)} samples "
      f"({df_balanced['label'].value_counts().to_dict()})")

# Split
train_texts, val_texts, train_labels, val_labels = train_test_split(
    df_balanced["text"].tolist(), df_balanced["label_id"].tolist(), 
    test_size=0.2, random_state=42
)

# Tokenizer
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

class LeakDataset(torch.utils.data.Dataset):
    def __init__(self, texts, labels):
        self.encodings = tokenizer(texts, truncation=True, padding=True, max_length=256)
        self.labels = labels

    def __getitem__(self, idx):
        item = {key: torch.tensor(val[idx]) for key, val in self.encodings.items()}
        item["labels"] = torch.tensor(self.labels[idx])
        return item

    def __len__(self):
        return len(self.labels)

train_dataset = LeakDataset(train_texts, train_labels)
val_dataset = LeakDataset(val_texts, val_labels)

# Model setup
model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME, num_labels=2)

# ✅ Manual training loop (older Transformers-friendly)
training_args = TrainingArguments(
    output_dir=OUTPUT_DIR,
    num_train_epochs=3,
    per_device_train_batch_size=8,
    per_device_eval_batch_size=8,
    warmup_steps=50,
    weight_decay=0.01,
    logging_dir='./logs',
    logging_steps=10,
    save_total_limit=2,
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=val_dataset,
)

# ✅ Train model
trainer.train()

# ✅ Evaluate model
predictions = trainer.predict(val_dataset)
pred_labels = predictions.predictions.argmax(-1)
print("\n🎯 Model Evaluation Report:")
print(classification_report(val_labels, pred_labels, target_names=["non-leak", "leak"]))
print("✅ Accuracy:", accuracy_score(val_labels, pred_labels))

# ✅ Save model
model.save_pretrained(OUTPUT_DIR)
tokenizer.save_pretrained(OUTPUT_DIR)
print(f"✅ Balanced model saved to {OUTPUT_DIR}")
