# Weather App

Aplicativo de previsão do tempo: pesquise uma cidade para ver a temperatura, a umidade e a previsão dos próximos dias. Os dados vêm da API do [OpenWeather](https://openweathermap.org/).

## Tecnologias

Python, Streamlit, Requests, OpenWeather API (JSON), python-dotenv.

## Como rodar

1. Crie uma conta em https://openweathermap.org e gere uma API key (o plano gratuito basta). Uma chave nova pode levar algumas horas para ser ativada.
2. Instale as dependências:
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Configure a chave:
   ```bash
   cp .env.example .env
   # edite .env e preencha OPENWEATHER_API_KEY
   ```
4. Inicie o app:
   ```bash
   streamlit run app.py
   ```
