from fastapi import FastAPI
from .database import Base, engine
from . import models  # noqa: F401 - registers SQLAlchemy models
from .routes import router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Booking Service",
    description="Microservice responsible for reservations and booking availability.",
    version="1.0.0",
)
app.include_router(router)

@app.get("/")
def home():
    return {"message": "Booking Service is running. Visit /docs to test it."}

@app.get("/health")
def health():
    return {"status": "ok", "service": "booking-service"}
