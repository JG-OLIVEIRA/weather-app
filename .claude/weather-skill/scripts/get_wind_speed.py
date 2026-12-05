"""Fetch live wind speed from OpenWeather via the project's weather_api module."""

import argparse
import sys
from pathlib import Path

# weather_api.py lives at the project root: .claude/weather-skill/scripts/ -> 3 levels up.
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import weather_api  # noqa: E402


def get_wind_speed(location: str) -> str:
  """Return the current wind speed for a location (API returns m/s with units=metric)."""
  data = weather_api.get_current_weather(location)
  speed = data["wind_speed"]
  return f"{speed:.1f} m/s ({speed * 3.6:.0f} km/h) em {data['city']}, {data['country']}"


if __name__ == "__main__":
  parser = argparse.ArgumentParser()
  parser.add_argument("--location", type=str, required=True)
  args = parser.parse_args()

  try:
    print(get_wind_speed(args.location))
  except weather_api.WeatherApiError as exc:
    print(f"Erro: {exc}", file=sys.stderr)
    sys.exit(1)
