# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Weather forecast app (spec in `.llm/prd.md`, written in Portuguese). The user searches for a city and sees its current temperature, humidity and the forecast for the next days. UI text is in Portuguese (pt-BR).

## Commands

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then set OPENWEATHER_API_KEY
streamlit run app.py
python -c "import weather_api as w; print(w.get_current_weather('Lisboa'))"   # quick API check
```

There are no automated tests or linter configured yet.

## Architecture

- `weather_api.py` is the only module that talks to OpenWeather. It uses only the free 2.5 endpoints (`/weather` and `/forecast`) with `units=metric` and `lang=pt_br`, and loads the API key from `.env` with python-dotenv. HTTP errors map to its own exceptions: `ApiKeyError` (401 or missing key), `CityNotFoundError` (404) and `WeatherApiError` (the base class, for network errors and any other status). `get_forecast` turns the 3-hour blocks into one entry per day, using the city's local timezone offset and leaving out today.
- `app.py` is the Streamlit UI. It calls the API through `fetch_weather`, which is cached with `st.cache_data(ttl=600)`, and shows each exception as a user-facing message. Keep HTTP and parsing logic out of this file.
