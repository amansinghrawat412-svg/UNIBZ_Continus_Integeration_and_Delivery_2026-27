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
