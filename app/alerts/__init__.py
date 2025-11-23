# app/alerts/__init__.py
from .socket_emitter import start_background_emitter

__all__ = ["start_background_emitter"]
