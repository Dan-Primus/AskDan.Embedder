# Re-export app so `from embed_server import app` works
from .main import app as app

__all__ = ["app"]
