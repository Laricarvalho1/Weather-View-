from pydantic import BaseModel, Field
from typing import Optional

class WeatherRequest(BaseModel):
    location: str = Field(..., example="São Paulo, BR")
    date: str = Field(..., example="2025-10-15")  # YYYY-MM-DD
    variables: Optional[list[str]] = Field(default=["temp_max", "precip"], description="variables of interest")

class ProbabilityItem(BaseModel):
    variable: str
    threshold: float
    operator: str  # '>' or '<' etc
    probability: float  # 0..100

class WeatherResponse(BaseModel):
    location: str
    date: str
    results: list[ProbabilityItem]
    metadata: dict
