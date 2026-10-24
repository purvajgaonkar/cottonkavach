"""
Backend tests. Run from backend/:  python -m unittest discover tests -v

Importing this package first points the app at a throw-away SQLite
database, the demo disease model and no market sync, so tests need no
model files, network or API keys.
"""
import os
import tempfile
from pathlib import Path

_TMP = tempfile.mkdtemp()
os.environ.update({
    "DATABASE_URL": f"sqlite:///{Path(_TMP, 'test.db').as_posix()}",
    "USE_MOCK_MODEL": "true",
    "MARKET_AUTO_SYNC": "false",
    "GEMINI_API_KEY": "",
    "PIN_LOGIN_ENABLED": "true",
    # Feature tests call the API without tokens; tests/test_sessions.py switches this on.
    "AUTH_REQUIRED": "false",
})
