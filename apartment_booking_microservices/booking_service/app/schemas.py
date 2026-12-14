from datetime import date
from pydantic import BaseModel, ConfigDict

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
