"""WSGI entry point for production deployment (Render, Gunicorn)."""
from app import create_app

app = create_app()
