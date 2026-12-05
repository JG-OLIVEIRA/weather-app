---
name: weather-skill
description: A skill that provides live weather information (current conditions, forecast, humidity, wind) from OpenWeather.
---

Step 1: For the current weather and forecast, run `.venv/bin/python .claude/weather-skill/scripts/get_current_weather.py --location "<city>"` from the project root (needs OPENWEATHER_API_KEY in `.env`).
Step 2: If humidity is requested, run `.venv/bin/python .claude/weather-skill/scripts/get_humidity.py --location "<city>"` from the project root.
Step 3: If wind speed is requested, run `.venv/bin/python .claude/weather-skill/scripts/get_wind_speed.py --location "<city>"` from the project root.
Step 4: Provide the update to the user.
