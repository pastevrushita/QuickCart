from fastapi.testclient import TestClient

from app.main import app
from app.database.connection import get_db


client = TestClient(app)


class FakeQuery:
    def filter(self, *args, **kwargs):
        return self

    def first(self):
        return None


class FakeDB:
    def query(self, model):
        return FakeQuery()


def test_homepage():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "Online"


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_missing_product():
    app.dependency_overrides[get_db] = lambda: FakeDB()

    try:
        response = client.get("/products/999999999")
        assert response.status_code == 404
        assert response.json()["detail"] == "Product not found"
    finally:
        app.dependency_overrides.pop(get_db, None)
