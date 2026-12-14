from sqlalchemy import Column, Date, Integer, String
from .database import Base

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    # This is an ID owned by Apartment Service, not a cross-database foreign key.
    apartment_id = Column(Integer, nullable=False, index=True)
    guest_name = Column(String, nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    status = Column(String, default="confirmed", nullable=False)
