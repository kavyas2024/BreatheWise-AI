# BreatheWise AI 🌿

## Live demo

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://kavyas2024-breathewise-ai-app-6t9m7v.streamlit.app/)

**Try BreatheWise AI:** https://kavyas2024-breathewise-ai-app-6t9m7v.streamlit.app/

**An AI-powered urban air-quality assistant for families and communities.**

BreatheWise AI helps users understand local air quality, explore pollutant levels, and receive practical, easy-to-understand guidance. The app uses the Open-Meteo Air Quality API (no API key required for air-quality data) and Google Gemini for optional plain-language explanations. If Gemini is unavailable or not configured, the dashboard falls back to transparent, rule-based guidance.

## Features

- Search across India for cities, towns and villages indexed by the location provider, with multiple matching results and state/district labels.
- Retrieve current air-quality readings for the selected location.
- View US AQI, PM2.5, PM10, ozone, nitrogen dioxide, sulphur dioxide and carbon monoxide when available.
- Explore hourly pollutant trends.
- Get instant rule-based plain-language guidance, plus an optional expanded Gemini explanation on demand.
- Responsive Streamlit dashboard with clear pollutant cards and charts.
- No paid API key required for the core experience.

## Tech stack

- Python
- Streamlit
- Pandas
- Plotly
- Requests
- Open-Meteo Geocoding and Air Quality APIs

## Run locally

1. Install Python 3.10 or later.
2. Clone this repository:
   ```bash
   git clone https://github.com/kavyas2024/BreatheWise-AI.git
   cd BreatheWise-AI
   ```
3. Create and activate a virtual environment (recommended).
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Start the app:
   ```bash
   streamlit run app.py
   ```

## Data and limitations

Air-quality data is retrieved from Open-Meteo. Availability, update frequency, and geographic coverage depend on the upstream provider. A place must be present in the provider's geocoding database; very small or unlisted settlements may not appear. The selected coordinates represent a model grid location, not necessarily a sensor in that exact settlement. AQI is an indicator, not a medical diagnosis. The app provides general educational guidance and should not replace local public-health advice or medical care. Always check the timestamp and your local authority's guidance.

Instant rule-based insights are displayed immediately without waiting for an AI request. Users can optionally request an expanded Gemini explanation, which may take longer because it calls the Gemini API. All guidance is educational and does not diagnose health conditions. Store the Gemini API key in Streamlit Secrets as `GEMINI_API_KEY`; never commit it to the repository.

## Project structure

```
BreatheWise-AI/
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Roadmap

- [x] Initial Streamlit dashboard foundation
- [x] City search and live air-quality retrieval
- [x] Pollutant visualizations and explainable guidance
- [ ] Add historical comparisons and saved locations
- [x] Add instant explainable insights and optional Gemini explanations
- [ ] Add automated tests and deployment

## Author

Kavya S
