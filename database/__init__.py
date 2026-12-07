"""Data layer. Importing it also loads settings from a `.env` file in the
project root (if there is one), so `main.py` and `database.seed` see the
same ITAM_* values. Real environment variables always win."""
from pathlib import Path as _Path

try:
    from dotenv import load_dotenv as _load_dotenv
except ImportError:  # python-dotenv not installed: fall back to real env vars only
    _load_dotenv = None

if _load_dotenv is not None:
    _load_dotenv(_Path(__file__).resolve().parents[1] / ".env", override=False)
