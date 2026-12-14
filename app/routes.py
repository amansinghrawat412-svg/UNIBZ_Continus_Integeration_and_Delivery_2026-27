from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from .database import get_db
from .models import Apartment, Booking
from .schemas import (
    ApartmentCreate, ApartmentUpdate, ApartmentOut,
    BookingCreate, BookingUpdate, BookingOut
)

router = APIRouter()

# ---- APARTMENTS ----
@router.post("/apartments", response_model=ApartmentOut, status_code=201)
def create_apartment(data: ApartmentCreate, db: Session = Depends(get_db)):
    apartment = Apartment(**data.model_dump())
    db.add(apartment)
    db.commit()
    db.refresh(apartment)
    return apartment

@router.get("/apartments", response_model=list[ApartmentOut])
def list_apartments(db: Session = Depends(get_db)):
    return db.query(Apartment).all()

@router.get("/apartments/{apartment_id}", response_model=ApartmentOut)
def get_apartment(apartment_id: int, db: Session = Depends(get_db)):
    apartment = db.query(Apartment).filter(Apartment.id == apartment_id).first()
    if not apartment:
        raise HTTPException(404, "Apartment not found")
    return apartment

@router.put("/apartments/{apartment_id}", response_model=ApartmentOut)
def update_apartment(apartment_id: int, data: ApartmentUpdate, db: Session = Depends(get_db)):
    apartment = db.query(Apartment).filter(Apartment.id == apartment_id).first()
    if not apartment:
        raise HTTPException(404, "Apartment not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(apartment, key, value)
    db.commit()
    db.refresh(apartment)
    return apartment

@router.delete("/apartments/{apartment_id}", status_code=204)
def delete_apartment(apartment_id: int, db: Session = Depends(get_db)):
    apartment = db.query(Apartment).filter(Apartment.id == apartment_id).first()
    if not apartment:
        raise HTTPException(404, "Apartment not found")
    active = db.query(Booking).filter(
        Booking.apartment_id == apartment_id, Booking.status == "confirmed"
    ).first()
    if active:
        raise HTTPException(400, "Cancel confirmed bookings before deleting this apartment")
    db.delete(apartment)
    db.commit()

# ---- AVAILABILITY SEARCH ----
@router.get("/apartments/search/available", response_model=list[ApartmentOut])
def search_available_apartments(
    start_date: date = Query(...),
    end_date: date = Query(...),
    db: Session = Depends(get_db),
):
    if start_date >= end_date:
        raise HTTPException(400, "end_date must be later than start_date")
    overlapping = db.query(Booking.apartment_id).filter(
        Booking.status == "confirmed",
        Booking.start_date < end_date,
        Booking.end_date > start_date,
    )
    return db.query(Apartment).filter(
        Apartment.available == True,
        Apartment.id.notin_(overlapping)
    ).all()

# ---- BOOKINGS ----
def check_dates(start_date: date, end_date: date):
    if start_date >= end_date:
        raise HTTPException(400, "end_date must be later than start_date")

def check_apartment(db: Session, apartment_id: int):
    apartment = db.query(Apartment).filter(Apartment.id == apartment_id).first()
    if not apartment or not apartment.available:
        raise HTTPException(404, "Apartment not found or not available for booking")
    return apartment

def has_overlap(db: Session, apartment_id: int, start_date: date, end_date: date, exclude_id=None):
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
    check_apartment(db, data.apartment_id)
    if has_overlap(db, data.apartment_id, data.start_date, data.end_date):
        raise HTTPException(409, "Apartment is already booked for some of these dates")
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
    if not booking:
        raise HTTPException(404, "Booking not found")
    return booking

@router.put("/bookings/{booking_id}", response_model=BookingOut)
def update_booking(booking_id: int, data: BookingUpdate, db: Session = Depends(get_db)):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(404, "Booking not found")
    if booking.status == "cancelled":
        raise HTTPException(400, "Cancelled bookings cannot be changed")
    values = data.model_dump(exclude_unset=True)
    apartment_id = values.get("apartment_id", booking.apartment_id)
    start_date = values.get("start_date", booking.start_date)
    end_date = values.get("end_date", booking.end_date)
    check_dates(start_date, end_date)
    check_apartment(db, apartment_id)
    if has_overlap(db, apartment_id, start_date, end_date, exclude_id=booking.id):
        raise HTTPException(409, "Apartment is already booked for some of these dates")
    for key, value in values.items():
        setattr(booking, key, value)
    db.commit()
    db.refresh(booking)
    return booking

@router.patch("/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(booking_id: int, db: Session = Depends(get_db)):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(404, "Booking not found")
    if booking.status == "cancelled":
        raise HTTPException(400, "Booking is already cancelled")
    booking.status = "cancelled"
    db.commit()
    db.refresh(booking)
    return booking
