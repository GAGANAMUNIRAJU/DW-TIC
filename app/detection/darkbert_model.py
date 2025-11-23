# app/detection/darkbert_model.py
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

class DarkBERTClassifier:
    """Contextual leak detection classifier using DistilBERT."""
    
    def __init__(self, model_name="distilbert-base-uncased"):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_name, num_labels=2)
        self.model.to(self.device)

    def predict(self, text: str):
        """Return label + confidence."""
        inputs = self.tokenizer(text, return_tensors="pt", truncation=True, padding=True).to(self.device)
        with torch.no_grad():
            outputs = self.model(**inputs)
            probs = torch.nn.functional.softmax(outputs.logits, dim=-1)
            label = torch.argmax(probs, dim=1).item()
            confidence = probs[0][label].item()
        return "leak" if label == 1 else "non-leak", confidence
    # app/detection/darkbert_model.py (append at bottom)
def load_model(model_name="./fine_tuned_darkbert"):
    """Compatibility loader used by tests / external callers."""
    return DarkBERTClassifier(model_name=model_name)

