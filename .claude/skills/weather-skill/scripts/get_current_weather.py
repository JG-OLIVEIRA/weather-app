"""Fetch the current weather and the next days' forecast from OpenWeather via weather_api."""

import argparse
import sys
from pathlib import Path

# weather_api.py lives at the project root: .claude/weather-skill/scripts/ -> 3 levels up.
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import weather_api  # noqa: E402


def get_current_weather(location: str) -> str:
  """Return a short report: current condition and temperature, plus the daily forecast."""
  now = weather_api.get_current_weather(location)
  lines = [
      f"Local: {now['city']}, {now['country']}",
      f"Condição: {now['description']}",
      f"Temperatura: {now['temp']:.0f} °C (sensação de {now['feels_like']:.0f} °C)",
      "Previsão:",
  ]
  for day in weather_api.get_forecast(location):
    lines.append(
        f"  {day['date']:%d/%m}: {day['description']}, "
        f"{day['temp_min']:.0f}–{day['temp_max']:.0f} °C"
    )
  return "\n".join(lines)


if __name__ == "__main__":
  parser = argparse.ArgumentParser()
  parser.add_argument("--location", type=str, required=True)
  args = parser.parse_args()

  try:
    print(get_current_weather(args.location))
  except weather_api.WeatherApiError as exc:
    print(f"Erro: {exc}", file=sys.stderr)
    sys.exit(1)
