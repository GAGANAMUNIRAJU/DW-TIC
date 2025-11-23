# app/models.py
from app import db
from datetime import datetime

# ========================
#  Source Table
# ========================
class Source(db.Model):
    __tablename__ = 'source'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), unique=True, nullable=False)
    url = db.Column(db.String(512))
    records = db.relationship('Record', backref='source', lazy=True)


# ========================
#  Record Table
# ========================
class Record(db.Model):
    __tablename__ = 'record'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(512))
    clean_text = db.Column(db.Text)
    raw_json = db.Column(db.Text)  # Store fetched/simulated data
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    source_id = db.Column(db.Integer, db.ForeignKey('source.id'))
    label = db.Column(db.String(20))
    confidence = db.Column(db.Float)


    indicators = db.relationship('Indicator', backref='record', lazy=True)


# ========================
#  Indicator Table
# ========================
class Indicator(db.Model):
    __tablename__ = 'indicator'
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(100))
    value = db.Column(db.String(512))
    record_id = db.Column(db.Integer, db.ForeignKey('record.id'))
    risk_label = db.Column(db.Integer, nullable=True)  # 0=Low, 1=High

    alerts = db.relationship('Alert', backref='indicator', lazy=True)


# ========================
#  Alert Table
# ========================
class Alert(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    indicator_id = db.Column(db.Integer, db.ForeignKey('indicator.id'))
    message = db.Column(db.String(512))
    severity = db.Column(db.String(50))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)  # ✅ Add this line




# ========================
#  Actor Table (Optional)
# ========================
class Actor(db.Model):
    __tablename__ = 'actor'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255))
    role = db.Column(db.String(255))
    description = db.Column(db.Text)
