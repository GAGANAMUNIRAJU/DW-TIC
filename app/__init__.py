# app/__init__.py
import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_socketio import SocketIO
from dotenv import load_dotenv

db = SQLAlchemy()
socketio = SocketIO(cors_allowed_origins="*")

def create_app(config_path=None):
    app = Flask(__name__, instance_relative_config=True)
    load_dotenv(os.path.join(os.path.dirname(__file__), '../config/.env'))
    # Default config
    os.makedirs(app.instance_path, exist_ok=True)
    # Compute absolute path to instance/darkweb_ai.db
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    db_path = os.path.join(base_dir, 'instance', 'darkweb_ai.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    app.register_blueprint(xai_bp)
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)
    socketio.init_app(app)
    with app.app_context():
        from app import models  # <-- This line registers all tables
        db.create_all()
    # inside create_app(config_path=None):
    # ...
    from app.dashboard import bp as dashboard_bp
    app.register_blueprint(dashboard_bp)

    # Register a simple health route
    @app.route('/health')
    def health():
        return {"status": "ok", "service": "DW-TIC v1"}, 200
    return app
from app.xai.routes import xai_bp
# inside create_app()

