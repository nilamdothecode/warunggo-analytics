"""
A starter test suite using pytest + FastAPI's TestClient.

Run with:
    pytest

These tests use a separate in-memory SQLite database so they never touch
your real data. This is a small but real example of how to test an API
properly — worth showing in a portfolio.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import MenuItem

# A throwaway in-memory database. StaticPool keeps every connection pointed
# at the SAME in-memory database — without it, each connection would get its
# own empty one and the app wouldn't see the rows the test just inserted.
test_engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(bind=test_engine)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=test_engine)
    # Seed one menu item to order against.
    db = TestingSession()
    db.add(MenuItem(id=1, name="Roti Canai", price=1.50, category="Main"))
    db.commit()
    db.close()
    yield
    Base.metadata.drop_all(bind=test_engine)


client = TestClient(app)


def test_health():
    res = client.get("/")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_create_and_total():
    res = client.post(
        "/orders",
        json={"customer_name": "Aiman", "items": [{"menu_item_id": 1, "quantity": 3}]},
    )
    assert res.status_code == 201
    body = res.json()
    assert body["customer_name"] == "Aiman"
    assert body["total"] == 4.50  # 3 x 1.50


def test_reject_unknown_menu_item():
    res = client.post(
        "/orders",
        json={"customer_name": "Siti", "items": [{"menu_item_id": 999, "quantity": 1}]},
    )
    assert res.status_code == 400
