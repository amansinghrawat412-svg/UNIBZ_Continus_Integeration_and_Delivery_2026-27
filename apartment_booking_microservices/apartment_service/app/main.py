from fastapi import FastAPI
from .database import Base, engine
from . import models  # noqa: F401 - registers SQLAlchemy models
from .routes import router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Apartment Service",
    description="Microservice responsible for apartment information and management.",
    version="1.0.0",
)
app.include_router(router)

@app.get("/")
def home():
    return {"message": "Apartment Service is running. Visit /docs to test it."}

@app.get("/health")
def health():
    return {"status": "ok", "service": "apartment-service"}
