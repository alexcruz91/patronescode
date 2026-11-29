import json
import os
import shutil
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from app import app as flask_app  # noqa: E402
from utils.database_connection import DatabaseConnection  # noqa: E402

TOKEN = {"Authorization": "abcd12345"}


@pytest.fixture
def db_path(tmp_path):
    """Copia de db.json para que las pruebas nunca modifiquen los datos reales."""
    path = tmp_path / "db.json"
    shutil.copy(os.path.join(ROOT, "db.json"), path)
    DatabaseConnection.reset_instance()
    DatabaseConnection(str(path))
    yield path
    DatabaseConnection.reset_instance()


@pytest.fixture
def client(db_path):
    flask_app.config["TESTING"] = True
    return flask_app.test_client()


def read_db(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
