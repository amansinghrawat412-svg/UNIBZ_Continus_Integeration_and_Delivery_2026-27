import os
import httpx
from fastapi import HTTPException

APARTMENT_SERVICE_URL = os.getenv(
    "APARTMENT_SERVICE_URL",
    "http://localhost:8001",
)

def get_apartment(apartment_id: int):
    """Ask Apartment Service whether this apartment exists and is bookable."""
    try:
        response = httpx.get(
            f"{APARTMENT_SERVICE_URL}/apartments/{apartment_id}",
            timeout=5.0,
        )
    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Apartment Service is unavailable. Please try again.",
        )

    if response.status_code == 404:
        raise HTTPException(status_code=404, detail="Apartment not found")
    if response.is_error:
        raise HTTPException(
            status_code=503,
            detail="Apartment Service returned an error.",
        )

    apartment = response.json()
    if not apartment.get("available", False):
        raise HTTPException(
            status_code=404,
            detail="Apartment not found or not available for booking",
        )
    return apartment

def list_apartments():
    try:
        response = httpx.get(f"{APARTMENT_SERVICE_URL}/apartments", timeout=5.0)
        response.raise_for_status()
        return response.json()
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Apartment Service is unavailable.")
    except httpx.HTTPStatusError:
        raise HTTPException(status_code=503, detail="Could not retrieve apartments.")
