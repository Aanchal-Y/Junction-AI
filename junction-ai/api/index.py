"""Vercel serverless entry point for Junction AI.

Re-exports the existing Flask app from ``backend/app.py`` so Vercel's
``@vercel/python`` builder can serve it as a WSGI handler. Also marks the
runtime as serverless via the ``VERCEL`` env var so the backend skips its
long-running phase-ticker thread.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
BACKEND_DIR = os.path.join(ROOT, "backend")

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

os.environ.setdefault("VERCEL", "1")

from app import app  # noqa: E402  (import after sys.path tweak)
