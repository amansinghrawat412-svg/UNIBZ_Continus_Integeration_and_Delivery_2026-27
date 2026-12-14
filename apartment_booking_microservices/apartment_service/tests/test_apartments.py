
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db


# Create a separate temporary database for testing
@pytest.fixture
def client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


# Test 1: Create an apartment
def test_create_apartment(client):
    response = client.post(
        "/apartments",
        json={
            "title": "Student Apartment",
            "address": "Bolzano, Italy",
            "description": "A comfortable apartment",
            "price_per_night": 75.0,
            "bedrooms": 2,
            "available": True,
        },
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Student Apartment"


# Test 2: List apartments
def test_list_apartments(client):
    client.post(
        "/apartments",
        json={
            "title": "Apartment One",
            "address": "Bolzano",
            "price_per_night": 60.0,
        },
    )

    response = client.get("/apartments")

    assert response.status_code == 200
    assert len(response.json()) == 1


# Test 3: Get an apartment
def test_get_apartment(client):
    create_response = client.post(
        "/apartments",
        json={
            "title": "Apartment Two",
            "address": "Merano",
            "price_per_night": 80.0,
        },
    )

    apartment_id = create_response.json()["id"]

    response = client.get(f"/apartments/{apartment_id}")

    assert response.status_code == 200
    assert response.json()["title"] == "Apartment Two"


# Test 4: Update an apartment
def test_update_apartment(client):
    create_response = client.post(
        "/apartments",
        json={
            "title": "Old Apartment",
            "address": "Bolzano",
            "price_per_night": 50.0,
        },
    )

    apartment_id = create_response.json()["id"]

    response = client.put(
        f"/apartments/{apartment_id}",
        json={"title": "Updated Apartment"},
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Apartment"


# Test 5: Delete an apartment (soft delete)
def test_delete_apartment(client):
    create_response = client.post(
        "/apartments",
        json={
            "title": "Apartment Three",
            "address": "Trento",
            "price_per_night": 90.0,
        },
    )

    apartment_id = create_response.json()["id"]

    response = client.delete(f"/apartments/{apartment_id}")

    assert response.status_code == 204

    # Verify that the record still exists but is unavailable
    get_response = client.get(f"/apartments/{apartment_id}")

    assert get_response.status_code == 200
    assert get_response.json()["available"] is False


# Test 6: Apartment not found
def test_apartment_not_found(client):
    response = client.get("/apartments/9999")

    assert response.status_code == 404


# Test 7: Reject invalid apartment price
def test_invalid_apartment_price(client):
    response = client.post(
        "/apartments",
        json={
            "title": "Invalid Apartment",
            "address": "Bolzano",
            "price_per_night": -50,
        },
    )

    assert response.status_code == 422
