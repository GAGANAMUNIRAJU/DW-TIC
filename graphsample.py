"""
generate_dwtic_flowchart.py

Creates a vertical block-flow diagram of the DW-TIC pipeline using graphviz.
Saves output as PNG and SVG in the current folder.
"""

from graphviz import Digraph

def make_flowchart(filename_base="dw_tic_flowchart"):
    g = Digraph('DW_TIC', format='png')
    g.attr(rankdir='TB', fontsize='10')

    # Global node style
    g.attr('node', shape='box', style='rounded,filled', fillcolor='#f7fbff',
           color='#2b6cb0', fontname='Helvetica', fontsize='10', margin='0.2')

    # Title node (wide)
    g.node('title', 'ENTERPRISE / GOVERNMENT ORGANIZATION\n(Security Operations Center • IT Dept • Employees)',
           fillcolor='#2b6cb0', fontcolor='white', fontsize='11')

    # Main system box
    g.node('system', 'DARKWEB THREAT INTELLIGENCE CENTER\n(Deployed on secure server)',
           fillcolor='#2b9bd9', fontcolor='white', fontsize='11')

    # LAYERS
    g.node('data_source',
           '1. DATA SOURCE LAYER\n• OSINT APIs (HIBP, IntelX, CODA)\n• Synthetic posts (safe)\n• Local JSON imports')

    g.node('collection',
           '2. DATA COLLECTION & STORAGE\n• async fetchers (aiohttp)\n• import scripts → SQLAlchemy\n• Tables: Source, Record, Indicator, Alert, Actor')

    g.node('cleaning',
           '3. TEXT CLEANING & NORMALIZATION\n• remove HTML/noise, de-obfuscation\n• tokenization, lemmatization (spaCy)\n• output → Record.clean_text')

    g.node('ai_detect',
           '4. AI DETECTION (DarkBERT / DistilBERT)\n• classify: leak / non-leak\n• confidence scores\n• regex + spaCy NER → Indicators')

    g.node('relation',
           '5. RELATION EXTRACTION & GRAPH\n• triples: (Actor → leaked → Email)\n• Neo4j (py2neo) storage\n• visualized via D3.js')

    g.node('risk',
           '6. RISK SCORING (XGBoost / LightGBM)\n• features: freq, actor reputation, confidence\n• output: Low / Medium / High → Alert table')

    g.node('dashboard',
           '7. DASHBOARD & VISUALIZATION\n• Live feed (Socket.IO)\n• Risk pie chart (Chart.js)\n• Neo4j graph (D3.js)\n• Color-coded alerts')

    g.node('alerting',
           '8. ALERTING & NOTIFICATION\n• WebSocket broadcast\n• SMS (Twilio), Email (SendGrid), Webhooks')

    g.node('xai',
           '9. XAI (SHAP / LIME)\n• token-level explanations\n• API: /api/xai/explain')

    g.node('testing',
           '10. TESTING & TRAINING\n• fine-tune DistilBERT\n• balanced dataset (leak / non-leak)\n• pytest pipeline')

    g.node('deploy',
           '11. DEPLOYMENT\n• Flask + FastAPI hybrid\n• Host: local or cloud (EC2, Azure)\n• Dashboard URL: /dashboard')

    # Edges: title -> system -> layers sequentially -> deploy
    g.edge('title', 'system', arrowhead='none')

    layer_nodes = [
        'data_source','collection','cleaning','ai_detect',
        'relation','risk','dashboard','alerting','xai','testing','deploy'
    ]

    g.edge('system', layer_nodes[0], arrowhead='vee')

    for a, b in zip(layer_nodes, layer_nodes[1:]):
        g.edge(a, b, arrowhead='vee')

    # Optional: cluster grouping (visual grouping) - Graphviz simple approach
    # Save files
    out_png = g.render(filename=filename_base, cleanup=True)
    print(f"Saved diagram to: {out_png}")

if __name__ == "__main__":
    make_flowchart()
