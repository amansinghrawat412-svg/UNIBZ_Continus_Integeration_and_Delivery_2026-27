from sqlalchemy import Boolean, Column, Float, Integer, String
from .database import Base

class Apartment(Base):
    __tablename__ = "apartments"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    address = Column(String, nullable=False)
    description = Column(String, default="")
    price_per_night = Column(Float, nullable=False)
    bedrooms = Column(Integer, default=1)
    available = Column(Boolean, default=True)
