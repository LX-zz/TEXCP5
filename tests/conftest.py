import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import room_manager, task_storage


@pytest.fixture(autouse=True)
def clean_state():
    task_storage.clear()
    room_manager.clear()
    yield
    task_storage.clear()
    room_manager.clear()


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client
