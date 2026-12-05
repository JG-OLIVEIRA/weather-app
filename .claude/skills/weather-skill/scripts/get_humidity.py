# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# Modified: fetches real humidity from OpenWeather via the project's weather_api module.

import argparse
import sys
from pathlib import Path

# weather_api.py lives at the project root: .claude/weather-skill/scripts/ -> 3 levels up.
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import weather_api  # noqa: E402


def get_humidity(location: str) -> str:
  """Fetch live humidity for a given location from OpenWeather."""
  data = weather_api.get_current_weather(location)
  return f"{data['humidity']}% em {data['city']}, {data['country']}"


if __name__ == "__main__":
  parser = argparse.ArgumentParser()
  parser.add_argument("--location", type=str, required=True)
  args = parser.parse_args()

  try:
    print(get_humidity(args.location))
  except weather_api.WeatherApiError as exc:
    print(f"Erro: {exc}", file=sys.stderr)
    sys.exit(1)
