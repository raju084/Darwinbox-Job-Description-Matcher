"""Vercel Python Serverless Function entrypoint for FastAPI."""

import sys
from pathlib import Path

# Add backend/ to sys.path so `from app...` imports work cleanly
BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.main import app  # noqa: E402, F401
