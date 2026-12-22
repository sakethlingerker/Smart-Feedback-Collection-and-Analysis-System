import os
import sys
import tempfile
from pathlib import Path

import pytest

# Ensure repo root is importable
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Configure isolated test environment BEFORE importing config/app (never touches .env or instance/feedback.db)
_TEST_TMPDIR = tempfile.TemporaryDirectory()
_TEST_DB_PATH = Path(_TEST_TMPDIR.name) / "test_feedback.db"
os.environ["DATABASE_URL"] = f"sqlite:///{_TEST_DB_PATH.as_posix()}"
os.environ["SECRET_KEY"] = "pytest-isolated-secret-key-not-for-production"
os.environ["FLASK_ENV"] = "testing"
os.environ["TESTING"] = "True"
os.environ["ADMIN_EMAIL"] = "admin@example.com"
os.environ["ADMIN_PASSWORD"] = "test-admin-password"

from app import app as flask_app  # noqa: E402
from models import db  # noqa: E402


@pytest.fixture()
def client():
    """Provide an isolated Flask test client backed by a fresh temporary SQLite DB."""
    flask_app.config["TESTING"] = True
    with flask_app.app_context():
        db.drop_all()
        db.create_all()
    with flask_app.test_client() as test_client:
        yield test_client
    with flask_app.app_context():
        db.session.remove()
        db.drop_all()
        db.engine.dispose()
