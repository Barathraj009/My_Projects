import os
import sys
import tempfile
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

# Point the app at a throwaway SQLite file BEFORE any app module is
# imported, so tests never touch the developer's real mailguard.db.
_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp_db.name}"

from fastapi.testclient import TestClient  # noqa: E402

from app.database import init_db  # noqa: E402
from app.main import app  # noqa: E402

init_db()


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def spam_example():
    return {
        "subject": "You Won a FREE Prize!",
        "body": (
            "Congratulations! You have been selected to receive a $5000 reward. "
            "Click here now to claim your prize!!! Limited time offer, act now!"
        ),
    }


@pytest.fixture()
def ham_example():
    return {
        "subject": "Meeting Tomorrow",
        "body": "Hi, just confirming that our project meeting is scheduled for 10 AM tomorrow.",
    }
