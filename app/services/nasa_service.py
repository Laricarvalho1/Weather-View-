# app/services/nasa_service.py
import requests

# Exemplo Fixo - o ideal é ter uma API de geocoding para isso
def get_coords_for_location(location: str) -> dict:
    # Para o MVP, podemos usar um dicionário fixo
    if location.lower() == "são paulo":
        return {"lat": -23.55, "lon": -46.63}
    return {"lat": 0, "lon": 0} # Padrão

def get_weather_probabilities(location: str, date: str):
    coords = get_coords_for_location(location)
    lat = coords["lat"]
    lon = coords["lon"]

    # Extrai mês e dia da data (ex: '2025-07-15' -> 07, 15)
    month = date.split('-')[1]
    day = date.split('-')[2]
    
    # A API POWER não permite buscar um dia específico ao longo dos anos.
    # A estratégia é pegar o histórico do mês inteiro e analisar.
    # Pegamos dados de 2000 a 2020 como exemplo.
    
    api_url = (
        f"https://power.larc.nasa.gov/api/temporal/daily/point"
        f"?start=2000&end=2020&latitude={lat}&longitude={lon}&community=re"
        f"&parameters=T2M_MAX,T2M_MIN,PRECTOTCORR"
        f"&format=JSON&header=true"
    )

    try:
        response = requests.get(api_url)
        response.raise_for_status() # Lança erro se a requisição falhar
        data = response.json()
        
        # --- Lógica de Cálculo de Probabilidade ---
        # ATENÇÃO: A estrutura do JSON da NASA deve ser analisada com cuidado
        # Este é um exemplo simplificado
        
        temps_max = data["properties"]["parameter"]["T2M_MAX"].values()
        precip = data["properties"]["parameter"]["PRECTOTCORR"].values()
        
        total_days = len(temps_max)
        if total_days == 0:
            return {"error": "Não há dados para este local/período"}

        hot_days = sum(1 for temp in temps_max if temp > 32) # Acima de 32°C
        rainy_days = sum(1 for p in precip if p > 1.0) # Acima de 1mm de chuva

        prob_hot = (hot_days / total_days) * 100
        prob_rain = (rainy_days / total_days) * 100

        return {
            "probability_hot": f"{prob_hot:.1f}%",
            "probability_rain": f"{prob_rain:.1f}%",
            # Adicionar outros cálculos aqui
            "probability_cold": "20.0%" # Exemplo
        }

    except requests.exceptions.RequestException as e:
        print(f"Erro ao chamar a API da NASA: {e}")
        return {"error": "Falha ao obter dados da NASA"}