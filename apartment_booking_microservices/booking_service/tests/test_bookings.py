
import os

# Use an isolated database during testing
os.environ["DATABASE_URL"] = "sqlite://"

import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
import app.routes as booking_routes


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


@pytest.fixture
def mock_apartment(monkeypatch):
    def fake_get_apartment(apartment_id):
        return {
            "id": apartment_id,
            "title": "Test Apartment",
            "available": True,
        }

    monkeypatch.setattr(
        booking_routes,
        "get_apartment",
        fake_get_apartment,
    )


def booking_data():
    return {
        "apartment_id": 1,
        "guest_name": "Test Guest",
        "start_date": "2027-01-10",
        "end_date": "2027-01-15",
    }


# Test 1: Create a booking
def test_create_booking(client, mock_apartment):
    response = client.post(
        "/bookings",
        json=booking_data(),
    )

    assert response.status_code == 201
    assert response.json()["guest_name"] == "Test Guest"
    assert response.json()["status"] == "confirmed"


# Test 2: List bookings
def test_list_bookings(client, mock_apartment):
    client.post("/bookings", json=booking_data())

    response = client.get("/bookings")

    assert response.status_code == 200
    assert len(response.json()) == 1


# Test 3: Get a booking
def test_get_booking(client, mock_apartment):
    created = client.post(
        "/bookings",
        json=booking_data(),
    )

    booking_id = created.json()["id"]

    response = client.get(f"/bookings/{booking_id}")

    assert response.status_code == 200
    assert response.json()["id"] == booking_id


# Test 4: Update a booking
def test_update_booking(client, mock_apartment):
    created = client.post(
        "/bookings",
        json=booking_data(),
    )

    booking_id = created.json()["id"]

    response = client.put(
        f"/bookings/{booking_id}",
        json={"guest_name": "Updated Guest"},
    )

    assert response.status_code == 200
    assert response.json()["guest_name"] == "Updated Guest"


# Test 5: Cancel a booking
def test_cancel_booking(client, mock_apartment):
    created = client.post(
        "/bookings",
        json=booking_data(),
    )

    booking_id = created.json()["id"]

    response = client.patch(
        f"/bookings/{booking_id}/cancel"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"


# Test 6: Prevent overlapping bookings
def test_overlapping_bookings(client, mock_apartment):
    client.post(
        "/bookings",
        json=booking_data(),
    )

    overlapping_data = {
        "apartment_id": 1,
        "guest_name": "Another Guest",
        "start_date": "2027-01-12",
        "end_date": "2027-01-18",
    }

    response = client.post(
        "/bookings",
        json=overlapping_data,
    )

    assert response.status_code == 409


# Test 7: Reject invalid booking dates
def test_invalid_booking_dates(client, mock_apartment):
    invalid_data = {
        "apartment_id": 1,
        "guest_name": "Test Guest",
        "start_date": "2027-01-15",
        "end_date": "2027-01-10",
    }

    response = client.post(
        "/bookings",
        json=invalid_data,
    )

    assert response.status_code == 400


# Test 8: Booking not found
def test_booking_not_found(client):
    response = client.get("/bookings/9999")

    assert response.status_code == 404


# Test 9: Search available apartments
def test_search_available_apartments(
    client,
    mock_apartment,
    monkeypatch,
):
    client.post(
        "/bookings",
        json=booking_data(),
    )

    monkeypatch.setattr(
        booking_routes,
        "list_apartments",
        lambda: [
            {"id": 1, "available": True},
            {"id": 2, "available": True},
        ],
    )

    response = client.get(
        "/apartments/search/available",
        params={
            "start_date": "2027-01-10",
            "end_date": "2027-01-15",
        },
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == 2
