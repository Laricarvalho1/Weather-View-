from fastapi import APIRouter, HTTPException
from app.models.weather_model import WeatherRequest, WeatherResponse, ProbabilityItem
from app.services.nasa_service import sample_based_probability
from typing import List
import re

router = APIRouter()

# thresholds padrão por variável (exemplo)
DEFAULT_THRESHOLDS = {
    "temp_max": {"threshold": 32.0, "operator": ">"},     # muito quente
    "temp_min": {"threshold": 5.0, "operator": "<"},      # muito frio
    "precip": {"threshold": 5.0, "operator": ">"},        # chuva relevante (mm)
    "wind_speed": {"threshold": 10.0, "operator": ">"},   # ventos fortes (m/s)
    "humidity": {"threshold": 80.0, "operator": ">"},     # muito úmido (%)
}

def parse_location(location: str) -> tuple:
    """
    Ex.: 'lat,lon' ou 'City, Country' (caso simples).
    Para demo, se for 'lat,lon' retornamos floats; caso contrário, lançamos erro pedindo lat/lon.
    """
    # procurar padrão "lat,lon"
    m = re.match(r"^\s*([-+]?[0-9]*\.?[0-9]+)\s*,\s*([-+]?[0-9]*\.?[0-9]+)\s*$", location)
    if m:
        lat = float(m.group(1))
        lon = float(m.group(2))
        return lat, lon
    raise HTTPException(status_code=422, detail="Location deve ser 'lat,lon' (por exemplo: -23.55,-46.63) para esta versão demo.")

@router.post("/", response_model=WeatherResponse)
def get_weather(req: WeatherRequest):
    """
    Recebe:
    {
      "location": "lat,lon",
      "date": "YYYY-MM-DD",
      "variables": ["temp_max","precip"]
    }
    Retorna probabilidades (percentuais) com base no dataset sample.csv
    """
    try:
        lat, lon = parse_location(req.location)
    except HTTPException as e:
        raise e

    results: List[ProbabilityItem] = []
    variables = req.variables or list(DEFAULT_THRESHOLDS.keys())

    for var in variables:
        if var not in DEFAULT_THRESHOLDS:
            # ignorar variáveis desconhecidas
            continue
        cfg = DEFAULT_THRESHOLDS[var]
        prob = sample_based_probability(lat=lat, lon=lon, date_str=req.date, variable=var, threshold=cfg["threshold"], operator=cfg["operator"])
        item = ProbabilityItem(variable=var, threshold=cfg["threshold"], operator=cfg["operator"], probability=prob)
        results.append(item)

    metadata = {
        "method": "historical_frequency_sample",
        "sample_rows_used": "window around day of year",
        "notes": "This demo uses a local sample.csv. Replace with NASA POWER calls for real data."
    }

    return WeatherResponse(location=req.location, date=req.date, results=results, metadata=metadata)
