"""Interface Streamlit do Weather App: mapa em tela cheia com um painel por cima."""

import streamlit as st

from map_component import full_screen_map
from weather_api import (
    ApiKeyError,
    CityNotFoundError,
    WeatherApiError,
    get_current_weather,
    get_forecast,
)

WEEKDAYS = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
MAP_KEY = "mapa"


def icon_url(icon: str) -> str:
    return f"https://openweathermap.org/img/wn/{icon}@2x.png"


@st.cache_data(ttl=600, show_spinner=False)
def fetch_by_city(city: str) -> tuple[dict, list[dict]]:
    return get_current_weather(city), get_forecast(city)


@st.cache_data(ttl=600, show_spinner=False)
def fetch_by_coords(lat: float, lon: float) -> tuple[dict, list[dict]]:
    return get_current_weather(lat=lat, lon=lon), get_forecast(lat=lat, lon=lon)


def _set_coords(value: dict) -> None:
    # Arredonda (~100 m) para reaproveitar o cache em cliques próximos.
    st.session_state.place = {"lat": round(value["lat"], 3), "lon": round(value["lon"], 3)}


def on_located() -> None:
    value = st.session_state[MAP_KEY].located or {}
    if "error" in value:
        st.session_state.gps_error = value["error"]
    elif "lat" in value:
        st.session_state.gps_error = None
        _set_coords(value)


def on_picked() -> None:
    value = st.session_state[MAP_KEY].picked or {}
    if "lat" in value:
        _set_coords(value)


def on_use_my_location() -> None:
    st.session_state.locate_request += 1


st.set_page_config(
    page_title="Previsão do tempo",
    page_icon=":material/partly_cloudy_day:",
    layout="wide",
)
st.session_state.setdefault("place", None)
st.session_state.setdefault("gps_error", None)
st.session_state.setdefault("locate_request", 0)

dark = st.context.theme.type == "dark"
panel_bg = "rgba(10, 21, 32, 0.92)" if dark else "rgba(245, 250, 255, 0.94)"
st.html(
    f"""
<style>
.st-key-painel {{
    position: fixed;
    top: 4.25rem;
    left: 1rem;
    z-index: 1;
    width: min(400px, calc(100vw - 2rem));
    max-height: calc(100vh - 5.5rem);
    overflow-y: auto;
    padding: 1rem;
    border-radius: 16px;
    background: {panel_bg};
    backdrop-filter: blur(6px);
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.25);
}}
</style>
"""
)

# Busca dos dados (antes de desenhar, para o mapa já receber o ponto certo)
place = st.session_state.place
current, forecast, error = None, [], None
if place:
    try:
        with st.spinner("Consultando..."):
            if "city" in place:
                current, forecast = fetch_by_city(place["city"])
            else:
                current, forecast = fetch_by_coords(place["lat"], place["lon"])
    except WeatherApiError as exc:
        error = exc

# Painel flutuante
with st.container(key="painel", gap="small"):
    st.subheader("Previsão do tempo", icon=":material/partly_cloudy_day:", anchor=False)

    with st.form("search", border=False, clear_on_submit=True):
        with st.container(horizontal=True, vertical_alignment="center", gap="small"):
            city = st.text_input(
                "Cidade",
                placeholder="Buscar cidade, ex.: São Paulo",
                label_visibility="collapsed",
            )
            submitted = st.form_submit_button("", icon=":material/search:", type="primary")
    if submitted and city.strip():
        st.session_state.place = {"city": city.strip()}
        st.rerun()

    st.button(
        "Usar minha localização",
        icon=":material/my_location:",
        on_click=on_use_my_location,
        type="tertiary",
    )

    if st.session_state.gps_error and not place:
        st.warning(
            "Não foi possível obter sua localização. Clique no mapa ou busque uma cidade.",
            title="Localização indisponível",
            icon=":material/location_disabled:",
        )

    if isinstance(error, CityNotFoundError):
        st.warning(
            "Verifique o nome e tente novamente.",
            title="Local não encontrado",
            icon=":material/location_off:",
        )
    elif isinstance(error, ApiKeyError):
        st.error(str(error), title="Problema com a chave da API", icon=":material/key_off:")
    elif error:
        st.error(str(error), title="Não foi possível obter os dados", icon=":material/cloud_off:")
    elif not current:
        st.info(
            "Permita o acesso à sua localização, clique em qualquer ponto do mapa "
            "ou busque uma cidade.",
            icon=":material/travel_explore:",
        )
    else:
        with st.container(border=True, gap="xsmall"):
            with st.container(horizontal=True, vertical_alignment="center", gap="small"):
                st.image(icon_url(current["icon"]), width=72, alt="")
                with st.container(gap="xsmall"):
                    name = current["city"] or "Local sem nome"
                    st.markdown(f"**:material/location_on: {name}**")
                    with st.container(horizontal=True, vertical_alignment="center", gap="small"):
                        if current["country"]:
                            st.badge(current["country"], color="blue")
                        st.caption(current["description"].capitalize())
                st.metric(
                    "Temperatura agora",
                    f"{current['temp']:.0f} °C",
                    label_visibility="collapsed",
                    width="content",
                )
            with st.container(horizontal=True, gap="small"):
                st.caption(f":material/accessibility_new: Sensação {current['feels_like']:.0f} °C")
                st.caption(f":material/humidity_percentage: Umidade {current['humidity']}%")
                st.caption(f":material/air: Vento {current['wind_speed'] * 3.6:.0f} km/h")

        if forecast:
            st.markdown("**:material/calendar_month: Próximos dias**")
            for day in forecast:
                cols = st.columns([1.4, 0.8, 1.6, 1], vertical_alignment="center", gap="small")
                cols[0].markdown(
                    f"**{WEEKDAYS[day['date'].weekday()]}** :gray[{day['date']:%d/%m}]"
                )
                cols[1].image(icon_url(day["icon"]), width=40, alt="")
                cols[2].caption(day["description"].capitalize())
                cols[3].markdown(f"**{day['temp_max']:.0f}°** :gray[{day['temp_min']:.0f}°]")
        else:
            st.caption("Previsão indisponível.")

        st.caption(
            f":material/my_location: {current['lat']:.4f}, {current['lon']:.4f} · "
            "clique no mapa para trocar o local"
        )

# Mapa de fundo, ocupando a janela inteira
full_screen_map(
    key=MAP_KEY,
    point=(current["lat"], current["lon"]) if current else None,
    theme="dark" if dark else "light",
    locate_request=st.session_state.locate_request,
    on_located=on_located,
    on_picked=on_picked,
)
