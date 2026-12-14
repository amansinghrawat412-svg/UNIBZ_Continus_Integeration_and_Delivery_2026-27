from datetime import date
from pydantic import BaseModel, ConfigDict, Field

class ApartmentCreate(BaseModel):
    title: str
    address: str
    description: str = ""
    price_per_night: float = Field(gt=0)
    bedrooms: int = Field(default=1, ge=0)
    available: bool = True

class ApartmentUpdate(BaseModel):
    title: str | None = None
    address: str | None = None
    description: str | None = None
    price_per_night: float | None = Field(default=None, gt=0)
    bedrooms: int | None = Field(default=None, ge=0)
    available: bool | None = None

class ApartmentOut(ApartmentCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)

class BookingCreate(BaseModel):
    apartment_id: int
    guest_name: str
    start_date: date
    end_date: date

class BookingUpdate(BaseModel):
    apartment_id: int | None = None
    guest_name: str | None = None
    start_date: date | None = None
    end_date: date | None = None

class BookingOut(BaseModel):
    id: int
    apartment_id: int
    guest_name: str
    start_date: date
    end_date: date
    status: str
    model_config = ConfigDict(from_attributes=True)
