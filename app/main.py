from fastapi import FastAPI
from app.routes import weather

app = FastAPI(title="Weather Probability API")

app.include_router(weather.router, prefix="/weather", tags=["weather"])

@app.get("/")
def root():
    return {"message": "Weather Probability API - running"}
