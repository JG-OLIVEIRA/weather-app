"""Interface Streamlit do Weather App."""

import streamlit as st

from weather_api import (
    ApiKeyError,
    CityNotFoundError,
    WeatherApiError,
    get_current_weather,
    get_forecast,
)

WEEKDAYS = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]


def icon_url(icon: str) -> str:
    return f"https://openweathermap.org/img/wn/{icon}@2x.png"


@st.cache_data(ttl=600, show_spinner=False)
def fetch_weather(city: str) -> tuple[dict, list[dict]]:
    return get_current_weather(city), get_forecast(city)


st.set_page_config(page_title="Previsão do Tempo", page_icon="🌤️")
st.title("🌤️ Previsão do Tempo")

with st.form("search"):
    city = st.text_input("Cidade", placeholder="Ex.: São Paulo")
    submitted = st.form_submit_button("Buscar")

if submitted:
    city = city.strip()
    if not city:
        st.warning("Digite o nome de uma cidade.")
        st.stop()

    try:
        with st.spinner("Consultando..."):
            current, forecast = fetch_weather(city)
    except CityNotFoundError:
        st.warning(f"Cidade **{city}** não encontrada. Verifique o nome e tente novamente.")
        st.stop()
    except ApiKeyError as exc:
        st.error(f"Problema com a chave da API: {exc}")
        st.stop()
    except WeatherApiError as exc:
        st.error(f"Não foi possível obter os dados: {exc}")
        st.stop()

    # Tempo atual
    header_icon, header_text = st.columns([1, 4])
    header_icon.image(icon_url(current["icon"]), width=90)
    header_text.subheader(f"{current['city']}, {current['country']}")
    header_text.write(current["description"].capitalize())

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Temperatura", f"{current['temp']:.0f} °C")
    c2.metric("Umidade", f"{current['humidity']}%")
    c3.metric("Sensação", f"{current['feels_like']:.0f} °C")
    c4.metric("Vento", f"{current['wind_speed'] * 3.6:.0f} km/h")

    # Próximos dias
    st.subheader("Próximos dias")
    if not forecast:
        st.info("Previsão indisponível.")
    else:
        for col, day in zip(st.columns(len(forecast)), forecast):
            with col:
                st.markdown(f"**{WEEKDAYS[day['date'].weekday()]}**")
                st.caption(day["date"].strftime("%d/%m"))
                st.image(icon_url(day["icon"]), width=60)
                st.write(f"{day['temp_max']:.0f}° / {day['temp_min']:.0f}°")
                st.caption(f"💧 {day['humidity']}%")
                st.caption(day["description"].capitalize())
