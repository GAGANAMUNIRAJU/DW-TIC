# train_model.py
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from transformers import AutoTokenizer, AutoModelForSequenceClassification, Trainer, TrainingArguments
import torch

MODEL_NAME = "distilbert-base-uncased"
DATA_PATH = "training_data.csv"
OUTPUT_DIR = "trained_darkbert_model"

# Load dataset
df = pd.read_csv(DATA_PATH)
df = df.dropna(subset=["text", "label"])
df["label_id"] = df["label"].map({"non-leak": 0, "leak": 1})

# Train/test split
train_texts, val_texts, train_labels, val_labels = train_test_split(
    df["text"].tolist(), df["label_id"].tolist(), test_size=0.2, random_state=42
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

# Training arguments (simplified for older Transformers versions)
training_args = TrainingArguments(
    output_dir=OUTPUT_DIR,
    num_train_epochs=2,
    per_device_train_batch_size=8,
    per_device_eval_batch_size=8,
    warmup_steps=50,
    weight_decay=0.01,
    logging_dir='./logs',
    logging_steps=10,
    save_total_limit=2,   # keep only latest checkpoints
)
from torch.utils.data import DataLoader
from torch import nn

# Compute class weights
import numpy as np
class_counts = np.bincount(df["label_id"])
class_weights = torch.tensor([1.0 / c for c in class_counts], dtype=torch.float)
loss_fn = nn.CrossEntropyLoss(weight=class_weights.to('cpu'))

# Trainer
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=val_dataset,
    compute_loss=lambda model, inputs: loss_fn(model(**inputs).logits, inputs["labels"])
)

# Train
trainer.train()

# Evaluate
predictions = trainer.predict(val_dataset)
pred_labels = predictions.predictions.argmax(-1)
print("\n🎯 Model Evaluation Report:")
print(classification_report(val_labels, pred_labels))
print("✅ Accuracy:", accuracy_score(val_labels, pred_labels))

# Save model
model.save_pretrained(OUTPUT_DIR)
tokenizer.save_pretrained(OUTPUT_DIR)
print(f"✅ Model saved to {OUTPUT_DIR}")
