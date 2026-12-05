"""Cliente da API OpenWeather (endpoints gratuitos 2.5)."""

import os
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.openweathermap.org/data/2.5"
TIMEOUT = 10


class WeatherApiError(Exception):
    """Falha de rede ou resposta inesperada da API."""


class ApiKeyError(WeatherApiError):
    """Chave da API ausente ou inválida."""


class CityNotFoundError(WeatherApiError):
    """Cidade não encontrada."""


def _get_api_key() -> str:
    key = os.getenv("OPENWEATHER_API_KEY", "").strip()
    if not key:
        raise ApiKeyError(
            "OPENWEATHER_API_KEY não definida. Copie .env.example para .env e preencha a chave."
        )
    return key


def _location_params(city: str | None, lat: float | None, lon: float | None) -> dict:
    if city:
        return {"q": city}
    if lat is not None and lon is not None:
        return {"lat": lat, "lon": lon}
    raise ValueError("Informe uma cidade ou as coordenadas (lat, lon).")


def _request(endpoint: str, location: dict) -> dict:
    params = {
        **location,
        "units": "metric",
        "lang": "pt_br",
        "appid": _get_api_key(),
    }
    try:
        response = requests.get(f"{BASE_URL}/{endpoint}", params=params, timeout=TIMEOUT)
    except requests.RequestException as exc:
        raise WeatherApiError(f"Erro de conexão com a API: {exc}") from exc

    if response.status_code == 401:
        raise ApiKeyError("Chave da API inválida ou ainda não ativada.")
    if response.status_code == 404:
        place = location.get("q") or f"{location.get('lat')}, {location.get('lon')}"
        raise CityNotFoundError(f"Local '{place}' não encontrado.")
    if not response.ok:
        raise WeatherApiError(f"Erro da API ({response.status_code}): {response.text}")
    return response.json()


def get_current_weather(
    city: str | None = None, *, lat: float | None = None, lon: float | None = None
) -> dict:
    """Tempo atual por nome de cidade ou por coordenadas."""
    data = _request("weather", _location_params(city, lat, lon))
    weather = data["weather"][0]
    return {
        "city": data["name"],
        "country": data.get("sys", {}).get("country", ""),
        "temp": data["main"]["temp"],
        "feels_like": data["main"]["feels_like"],
        "humidity": data["main"]["humidity"],
        "description": weather["description"],
        "icon": weather["icon"],
        "wind_speed": data.get("wind", {}).get("speed", 0.0),
        "lat": data["coord"]["lat"],
        "lon": data["coord"]["lon"],
    }


def get_forecast(
    city: str | None = None, *, lat: float | None = None, lon: float | None = None
) -> list[dict]:
    """Previsão diária agregada a partir dos blocos de 3h (exclui o dia de hoje)."""
    data = _request("forecast", _location_params(city, lat, lon))
    tz = timezone(timedelta(seconds=data["city"].get("timezone", 0)))
    today = datetime.now(tz).date()

    blocks_by_day: dict = defaultdict(list)
    for item in data["list"]:
        local_dt = datetime.fromtimestamp(item["dt"], tz)
        if local_dt.date() > today:
            blocks_by_day[local_dt.date()].append((local_dt, item))

    days = []
    for day, blocks in sorted(blocks_by_day.items()):
        temps_min = [b["main"]["temp_min"] for _, b in blocks]
        temps_max = [b["main"]["temp_max"] for _, b in blocks]
        humidities = [b["main"]["humidity"] for _, b in blocks]

        # Prefere o bloco mais próximo do meio-dia; senão, a condição mais frequente.
        midday = min(blocks, key=lambda pair: abs(pair[0].hour - 12))
        weather = midday[1]["weather"][0]
        if abs(midday[0].hour - 12) > 3:
            descriptions = Counter(b["weather"][0]["description"] for _, b in blocks)
            top = descriptions.most_common(1)[0][0]
            weather = next(b["weather"][0] for _, b in blocks if b["weather"][0]["description"] == top)

        days.append(
            {
                "date": day,
                "temp_min": min(temps_min),
                "temp_max": max(temps_max),
                "humidity": round(sum(humidities) / len(humidities)),
                "description": weather["description"],
                "icon": weather["icon"],
            }
        )
    return days
