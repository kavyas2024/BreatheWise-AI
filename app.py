from __future__ import annotations

from datetime import datetime
from typing import Any

import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from google import genai

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
AIR_QUALITY_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

st.set_page_config(
    page_title="BreatheWise AI | Air Quality Assistant",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

POLLUTANTS = {
    "pm2_5": ("PM2.5", "µg/m³", "Fine particles that can penetrate deep into the lungs."),
    "pm10": ("PM10", "µg/m³", "Inhalable particles such as dust, pollen and smoke."),
    "ozone": ("Ozone", "µg/m³", "Ground-level ozone can irritate the respiratory system."),
    "nitrogen_dioxide": ("Nitrogen dioxide", "µg/m³", "A gas commonly associated with traffic and combustion."),
    "sulphur_dioxide": ("Sulphur dioxide", "µg/m³", "A gas often associated with burning sulphur-containing fuels."),
    "carbon_monoxide": ("Carbon monoxide", "µg/m³", "A colourless gas produced by incomplete combustion."),
}

PRESET_CITIES = ["Bengaluru", "Chennai", "Mumbai", "Delhi", "Hyderabad", "Kolkata", "Pune"]


def get_json(url: str, params: dict[str, Any]) -> dict[str, Any]:
    """Fetch JSON from an upstream API with a clear timeout and error."""
    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=60 * 60, show_spinner=False)
def geocode_city(city: str) -> dict[str, Any] | None:
    payload = get_json(
        GEOCODING_URL,
        {"name": city, "count": 1, "language": "en", "format": "json"},
    )
    results = payload.get("results", [])
    return results[0] if results else None


@st.cache_data(ttl=15 * 60, show_spinner=False)
def get_air_quality(latitude: float, longitude: float, timezone: str) -> dict[str, Any]:
    current_fields = ",".join(["us_aqi", *POLLUTANTS.keys()])
    hourly_fields = ",".join(["us_aqi", *POLLUTANTS.keys()])
    return get_json(
        AIR_QUALITY_URL,
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": current_fields,
            "hourly": hourly_fields,
            "timezone": timezone or "auto",
            "forecast_days": 2,
        },
    )


def aqi_category(aqi: float | int | None) -> tuple[str, str]:
    if aqi is None:
        return "Unavailable", "No AQI reading was returned for this location."
    value = float(aqi)
    if value <= 50:
        return "Good", "Air quality is satisfactory; ordinary outdoor activities are generally fine."
    if value <= 100:
        return "Moderate", "Most people can continue normal activities. Unusually sensitive people may wish to take care."
    if value <= 150:
        return "Unhealthy for sensitive groups", "Sensitive people should reduce prolonged or heavy outdoor exertion."
    if value <= 200:
        return "Unhealthy", "Consider reducing prolonged outdoor exertion, especially if you are sensitive to air pollution."
    if value <= 300:
        return "Very unhealthy", "Avoid prolonged outdoor exertion and follow local public-health guidance."
    return "Hazardous", "Avoid outdoor exertion where possible and follow urgent local public-health guidance."


def build_insights(current: dict[str, Any]) -> list[str]:
    """Create transparent, rule-based guidance from available measurements."""
    insights: list[str] = []
    aqi = current.get("us_aqi")
    if aqi is not None:
        category, explanation = aqi_category(aqi)
        insights.append(f"**Overall AQI: {category}.** {explanation}")

    pm25 = current.get("pm2_5")
    if pm25 is not None and float(pm25) > 35:
        insights.append("**Fine particles are elevated.** Consider limiting strenuous outdoor activity and keeping windows closed during nearby pollution events.")
    elif pm25 is not None:
        insights.append("**Fine-particle reading is not elevated by this simple screening rule.** Continue checking local conditions, especially near busy roads.")

    ozone = current.get("ozone")
    if ozone is not None and float(ozone) > 100:
        insights.append("**Ozone is elevated.** If you notice irritation or breathing discomfort outdoors, move to a cleaner indoor environment.")

    if not insights:
        insights.append("Not enough current measurements were returned to generate a reliable summary. Try again later.")
    insights.append("These are general educational suggestions, not medical advice or a diagnosis.")
    return insights


@st.cache_data(ttl=15 * 60, show_spinner=False)
def generate_gemini_guidance(location: str, readings: dict[str, Any], api_key: str) -> str:
    """Generate cautious, plain-language air-quality guidance with Gemini."""
    client = genai.Client(api_key=api_key)
    prompt = (
        "You are BreatheWise AI, an educational air-quality information assistant. "
        f"Location: {location}. Latest available readings: {readings}. "
        "Explain these readings in simple, calm language and give 3 to 5 practical, "
        "general precautions based only on the supplied readings. Mention the US AQI "
        "category if available. Do not diagnose, predict individual health outcomes, "
        "invent readings or claim unsupported thresholds. Encourage users to follow "
        "official local advisories. State that this is educational, not medical advice."
    )
    response = client.models.generate_content(model="gemini-3.8-flash", contents=prompt)
    return (response.text or "").strip()


def value_or_none(value: Any) -> float | None:
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def main() -> None:
    st.markdown(
        """
        <style>
        .main {background: #f7faf9;}
        .block-container {padding-top: 2rem; padding-bottom: 3rem;}
        .hero {padding: 1.4rem 1.6rem; border-radius: 18px; background: linear-gradient(120deg,#e5f5ed,#eef5fb); margin-bottom: 1rem;}
        .hero h1 {margin: 0; color: #163b32;}
        .hero p {margin: .45rem 0 0; color: #42645a;}
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="hero"><h1>🌿 BreatheWise AI</h1><p>Understand the air around you. Make informed everyday choices.</p></div>',
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.header("📍 Choose a location")
        selected = st.selectbox("Popular Indian cities", PRESET_CITIES, index=0)
        custom_city = st.text_input("Or search another city", placeholder="e.g. Mysuru")
        city = custom_city.strip() or selected
        st.caption("Data source: Open-Meteo Air Quality API")
        st.divider()
        st.caption("Readings are indicative and may differ from local monitoring stations.")

    st.write("### Your local air-quality snapshot")
    if st.button("Check air quality", type="primary", use_container_width=True):
        st.session_state["requested_city"] = city

    requested_city = st.session_state.get("requested_city", city)

    try:
        with st.spinner(f"Finding {requested_city}..."):
            place = geocode_city(requested_city)
        if not place:
            st.warning("We couldn't find that city. Try a nearby larger city or check the spelling.")
            return

        place_name = place.get("name", requested_city)
        admin = place.get("admin1", "")
        country = place.get("country", "")
        location_label = ", ".join(part for part in [place_name, admin, country] if part)

        with st.spinner("Fetching the latest available air-quality data..."):
            data = get_air_quality(
                float(place["latitude"]),
                float(place["longitude"]),
                place.get("timezone", "auto"),
            )

        current = data.get("current", {})
        units = data.get("current_units", {})
        aqi = value_or_none(current.get("us_aqi"))
        category, explanation = aqi_category(aqi)

        st.markdown(f"**{location_label}**  ·  Coordinates: {place['latitude']:.3f}, {place['longitude']:.3f}")
        observed = current.get("time", "Time unavailable")
        st.caption(f"Provider timestamp: {observed} · AQI scale: US AQI")

        c1, c2, c3 = st.columns([1.15, 1, 1])
        with c1:
            st.metric("US Air Quality Index", f"{aqi:.0f}" if aqi is not None else "N/A", help=explanation)
            st.markdown(f"**{category}**")
        with c2:
            pm25 = value_or_none(current.get("pm2_5"))
            st.metric("PM2.5", f"{pm25:.1f} µg/m³" if pm25 is not None else "N/A")
        with c3:
            pm10 = value_or_none(current.get("pm10"))
            st.metric("PM10", f"{pm10:.1f} µg/m³" if pm10 is not None else "N/A")

        st.divider()
        st.subheader("Pollutant readings")
        metric_columns = st.columns(3)
        available_pollutants = []
        for index, (key, (label, default_unit, description)) in enumerate(POLLUTANTS.items()):
            val = value_or_none(current.get(key))
            if val is None:
                continue
            available_pollutants.append({"Pollutant": label, "Value": val, "Unit": units.get(key, default_unit)})
            with metric_columns[index % 3]:
                st.metric(label, f"{val:.1f} {units.get(key, default_unit)}")
                st.caption(description)

        if available_pollutants:
            chart_df = pd.DataFrame(available_pollutants)
            fig = px.bar(
                chart_df,
                x="Pollutant",
                y="Value",
                color="Pollutant",
                title="Current pollutant concentrations",
                hover_data=["Unit"],
            )
            fig.update_layout(showlegend=False, yaxis_title="Concentration (µg/m³)", xaxis_title="")
            st.plotly_chart(fig, use_container_width=True)

        st.divider()
        st.subheader("🧠 BreatheWise insight assistant")
        api_key = ""
        try:
            api_key = st.secrets.get("GEMINI_API_KEY", "")
        except Exception:
            api_key = ""  # Keep the dashboard usable before Secrets are configured.

        if api_key:
            readings_for_ai = {key: current.get(key) for key in ["us_aqi", *POLLUTANTS.keys()] if current.get(key) is not None}
            try:
                with st.spinner("Gemini is preparing a plain-language explanation..."):
                    ai_guidance = generate_gemini_guidance(location_label, readings_for_ai, api_key)
                if ai_guidance:
                    st.markdown(ai_guidance)
                    st.caption("AI-generated educational guidance powered by Google Gemini. This is not medical advice.")
                else:
                    st.info("Gemini returned no text. Showing the explainable fallback guidance instead.")
                    for insight in build_insights(current):
                        st.markdown(f"- {insight}")
            except Exception:
                st.warning("Gemini guidance is temporarily unavailable. Showing fallback guidance instead.")
                for insight in build_insights(current):
                    st.markdown(f"- {insight}")
        else:
            st.caption("Rule-based guidance is active. Add GEMINI_API_KEY in Streamlit Secrets to enable Gemini explanations.")
            for insight in build_insights(current):
                st.markdown(f"- {insight}")

        hourly = data.get("hourly", {})
        times = hourly.get("time", [])
        if times:
            st.divider()
            st.subheader("⏱️ Upcoming air-quality trend")
            trend_key = st.selectbox(
                "Choose a measure",
                ["us_aqi", "pm2_5", "pm10", "ozone"],
                format_func=lambda key: {
                    "us_aqi": "US AQI",
                    "pm2_5": "PM2.5",
                    "pm10": "PM10",
                    "ozone": "Ozone",
                }[key],
            )
            values = hourly.get(trend_key, [])
            trend_df = pd.DataFrame({"Time": times, "Value": values})
            trend_df["Time"] = pd.to_datetime(trend_df["Time"], errors="coerce")
            trend_df = trend_df.dropna(subset=["Time", "Value"]).head(24)
            if not trend_df.empty:
                trend_fig = px.line(trend_df, x="Time", y="Value", markers=True, title=f"Next available hourly forecast: {trend_key}")
                st.plotly_chart(trend_fig, use_container_width=True)
            else:
                st.info("Hourly trend data is not available for this measure.")

        st.caption("Source: Open-Meteo. Forecast and current values are model-based estimates, not necessarily readings from a nearby physical sensor.")

    except requests.RequestException as exc:
        st.error("We couldn't reach the air-quality service right now. Please check your internet connection and try again.")
        with st.expander("Technical details"):
            st.code(str(exc))
    except (KeyError, TypeError, ValueError) as exc:
        st.error("The service returned data in an unexpected format. Please try again later.")
        with st.expander("Technical details"):
            st.code(str(exc))

    st.divider()
    st.caption("BreatheWise AI · Built as an educational Business Analytics and AI portfolio project.")


if __name__ == "__main__":
    main()
