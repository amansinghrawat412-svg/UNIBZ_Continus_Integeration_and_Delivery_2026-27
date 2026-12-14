from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from .database import get_db
from .models import Apartment
from .schemas import ApartmentCreate, ApartmentOut, ApartmentUpdate

router = APIRouter()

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
    if apartment is None:
        raise HTTPException(status_code=404, detail="Apartment not found")
    return apartment

@router.put("/apartments/{apartment_id}", response_model=ApartmentOut)
def update_apartment(
    apartment_id: int,
    data: ApartmentUpdate,
    db: Session = Depends(get_db),
):
    apartment = db.query(Apartment).filter(Apartment.id == apartment_id).first()
    if apartment is None:
        raise HTTPException(status_code=404, detail="Apartment not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(apartment, key, value)
    db.commit()
    db.refresh(apartment)
    return apartment

@router.delete("/apartments/{apartment_id}", status_code=204)
def delete_apartment(apartment_id: int, db: Session = Depends(get_db)):
    # Soft-delete: keep the record so existing bookings retain a valid apartment_id.
    apartment = db.query(Apartment).filter(Apartment.id == apartment_id).first()
    if apartment is None:
        raise HTTPException(status_code=404, detail="Apartment not found")
    apartment.available = False
    db.commit()
    return Response(status_code=204)
