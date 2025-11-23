# app/relation/relation_extractor.py
import re, torch
from transformers import AutoTokenizer, AutoModelForTokenClassification
from torch.nn.functional import softmax
from py2neo import Graph, Node, Relationship
from app import create_app, db
from app.models import Record, Indicator
import os
from dotenv import load_dotenv

# Load .env
load_dotenv(os.path.join(os.path.dirname(__file__), '../../config/.env'))

app = create_app()

# Use lightweight model for contextual understanding
MODEL_NAME = "dslim/bert-base-NER"
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForTokenClassification.from_pretrained(MODEL_NAME)

# Connect to Neo4j
graph = Graph(os.getenv("NEO4J_URI"), auth=(os.getenv("NEO4J_USER"), os.getenv("NEO4J_PASSWORD")))

def extract_entities(text):
    """Extract named entities from text using BERT NER"""
    inputs = tokenizer(text, return_tensors="pt", truncation=True)
    outputs = model(**inputs).logits
    probs = softmax(outputs, dim=-1)
    predictions = torch.argmax(probs, dim=-1)[0]

    tokens = tokenizer.convert_ids_to_tokens(inputs["input_ids"][0])
    entities = []
    for token, pred_id in zip(tokens, predictions):
        label = model.config.id2label[pred_id.item()]
        if label != "O":
            entities.append((token.replace("##", ""), label))
    return entities

def detect_relations(text):
    """Detect rich relations from text content."""
    relations = []
    text_lower = text.lower()

    # Actor → leaked → Email/Password
    if "leak" in text_lower or "dump" in text_lower:
        if "email" in text_lower:
            relations.append(("Actor", "LEAKED", "Email"))
        if "password" in text_lower:
            relations.append(("Actor", "LEAKED", "Password"))

    # Email ↔ Password link
    if "email" in text_lower and "password" in text_lower:
        relations.append(("Email", "LINKED_TO", "Password"))

    # Actor → operates_on → Forum
    if "forum" in text_lower or "darkweb" in text_lower:
        relations.append(("Actor", "OPERATES_ON", "Forum"))

    # Dataset indicators
    if "dataset" in text_lower or "breach" in text_lower:
        relations.append(("Dataset", "CONTAINS", "Email"))

    return relations


# app/relation/relation_extractor.py (store_relations_in_neo4j)
from py2neo import Node, Relationship

def _safe_name(val, fallback_label):
    if not val or str(val).strip() == "":
        return f"<{fallback_label}_unknown>"
    return str(val)

def store_relations_in_neo4j(record, entities, relations):
    """Save entities and relations into Neo4j graph (safe, non-null names)."""
    # create/merge entity nodes
    for e, label in entities:
        node_name = _safe_name(e, label)
        node = Node(label, name=node_name)
        graph.merge(node, label, "name")

    # create relation edges using names
    for head, rel, tail in relations:
        head_name = _safe_name(head, head)
        tail_name = _safe_name(tail, tail)
        head_node = Node(head, name=head_name)
        tail_node = Node(tail, name=tail_name)
        graph.merge(head_node, head, "name")
        graph.merge(tail_node, tail, "name")
        graph.merge(Relationship(head_node, rel.upper(), tail_node))

    print(f"✅ Synced relations for record '{getattr(record, 'title', '<unk>')}'")


def run_relation_extraction():
    with app.app_context():
        records = Record.query.all()
        for record in records:
            print(f"🔍 Analyzing record: {record.title}")
            entities = extract_entities(record.clean_text or "")
            relations = detect_relations(record.clean_text or "")
            store_relations_in_neo4j(record, entities, relations)

if __name__ == "__main__":
    print("🧩 Starting Relation Extraction (Phase 6)...")
    run_relation_extraction()
    print("🎯 Relation Extraction Completed!")
