# BreatheWise AI 🌿

**An AI-powered urban air-quality assistant for families and communities.**

BreatheWise AI helps users understand local air quality, explore pollutant levels, and receive practical, easy-to-understand guidance. The first version uses the Open-Meteo Air Quality API (no API key required) and a transparent, explainable insight engine. An optional Gemini integration can be added later.

## Features

- Search for a city and retrieve its current air-quality readings.
- View US AQI, PM2.5, PM10, ozone, nitrogen dioxide, sulphur dioxide and carbon monoxide when available.
- Explore hourly pollutant trends.
- Get plain-language explanations and practical precaution suggestions.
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

Air-quality data is retrieved from Open-Meteo. Availability, update frequency, and geographic coverage depend on the upstream provider. AQI is an indicator, not a medical diagnosis. The app provides general educational guidance and should not replace local public-health advice or medical care. Always check the timestamp and your local authority's guidance.

The insight engine is rule-based and explainable in this starter release; it does not claim to diagnose health conditions. A future release can add a language model for conversational explanations.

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
- [ ] Add optional LLM-powered conversational assistant
- [ ] Add automated tests and deployment

## Author

Kavya S
