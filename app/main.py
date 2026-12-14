from fastapi import FastAPI
from .database import Base, engine
from . import models
from .routes import router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Apartment Booking API",
    description="Backend API for managing apartments and reservations.",
    version="1.0.0",
)

app.include_router(router)

@app.get("/")
def home():
    return {"message": "Apartment Booking API is running. Visit /docs to test it."}
