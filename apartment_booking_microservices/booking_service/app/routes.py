from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from .apartment_client import get_apartment, list_apartments
from .database import get_db
from .models import Booking
from .schemas import BookingCreate, BookingOut, BookingUpdate

router = APIRouter()

def check_dates(start_date: date, end_date: date):
    if start_date >= end_date:
        raise HTTPException(status_code=400, detail="end_date must be later than start_date")

def has_overlap(
    db: Session,
    apartment_id: int,
    start_date: date,
    end_date: date,
    exclude_id: int | None = None,
):
    query = db.query(Booking).filter(
        Booking.apartment_id == apartment_id,
        Booking.status == "confirmed",
        Booking.start_date < end_date,
        Booking.end_date > start_date,
    )
    if exclude_id is not None:
        query = query.filter(Booking.id != exclude_id)
    return query.first() is not None

@router.post("/bookings", response_model=BookingOut, status_code=201)
def create_booking(data: BookingCreate, db: Session = Depends(get_db)):
    check_dates(data.start_date, data.end_date)
    get_apartment(data.apartment_id)  # HTTP call to Apartment Service
    if has_overlap(db, data.apartment_id, data.start_date, data.end_date):
        raise HTTPException(
            status_code=409,
            detail="Apartment is already booked for some of these dates",
        )
    booking = Booking(**data.model_dump(), status="confirmed")
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking

@router.get("/bookings", response_model=list[BookingOut])
def list_bookings(db: Session = Depends(get_db)):
    return db.query(Booking).all()

@router.get("/bookings/{booking_id}", response_model=BookingOut)
def get_booking(booking_id: int, db: Session = Depends(get_db)):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if booking is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking

@router.put("/bookings/{booking_id}", response_model=BookingOut)
def update_booking(
    booking_id: int,
    data: BookingUpdate,
    db: Session = Depends(get_db),
):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if booking is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.status == "cancelled":
        raise HTTPException(status_code=400, detail="Cancelled bookings cannot be changed")

    values = data.model_dump(exclude_unset=True)
    apartment_id = values.get("apartment_id", booking.apartment_id)
    start_date = values.get("start_date", booking.start_date)
    end_date = values.get("end_date", booking.end_date)
    if apartment_id is None or start_date is None or end_date is None:
        raise HTTPException(status_code=422, detail="Booking fields cannot be null")

    check_dates(start_date, end_date)
    get_apartment(apartment_id)  # HTTP call to Apartment Service
    if has_overlap(db, apartment_id, start_date, end_date, exclude_id=booking.id):
        raise HTTPException(
            status_code=409,
            detail="Apartment is already booked for some of these dates",
        )

    for key, value in values.items():
        if value is not None:
            setattr(booking, key, value)
    db.commit()
    db.refresh(booking)
    return booking

@router.patch("/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(booking_id: int, db: Session = Depends(get_db)):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if booking is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.status == "cancelled":
        raise HTTPException(status_code=400, detail="Booking is already cancelled")
    booking.status = "cancelled"
    db.commit()
    db.refresh(booking)
    return booking

@router.get("/apartments/search/available")
def search_available_apartments(
    start_date: date = Query(...),
    end_date: date = Query(...),
    db: Session = Depends(get_db),
):
    check_dates(start_date, end_date)
    apartments = list_apartments()
    overlapping_ids = {
        row[0]
        for row in db.query(Booking.apartment_id).filter(
            Booking.status == "confirmed",
            Booking.start_date < end_date,
            Booking.end_date > start_date,
        ).all()
    }
    return [
        apartment
        for apartment in apartments
        if apartment.get("available", False)
        and apartment["id"] not in overlapping_ids
    ]
