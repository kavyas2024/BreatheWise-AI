from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from google import genai

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
AIR_QUALITY_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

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


@st.cache_data(ttl=60 * 60, show_spinner=False)
def search_indian_places(query: str) -> list[dict[str, Any]]:
    """Return multiple matching places, restricted to India."""
    payload = get_json(
        GEOCODING_URL,
        {
            "name": query,
            "count": 15,
            "language": "en",
            "format": "json",
            "countryCode": "IN",
        },
    )
    return payload.get("results", [])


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
    """Create immediate, deterministic plain-language guidance from available readings."""
    insights: list[str] = []
    aqi = value_or_none(current.get("us_aqi"))
    if aqi is not None:
        category, explanation = aqi_category(aqi)
        insights.append(f"**Overall AQI: {category} (US AQI {aqi:.0f}).** {explanation}")

    pm25 = value_or_none(current.get("pm2_5"))
    if pm25 is not None:
        if pm25 > 35:
            insights.append("**Fine particles are elevated.** Reduce strenuous outdoor activity, especially if you are sensitive to air pollution.")
        else:
            insights.append("**PM2.5 is currently lower than the app's simple 35 µg/m³ screening marker.** Keep checking conditions because pollution can change.")

    pm10 = value_or_none(current.get("pm10"))
    if pm10 is not None and pm25 is None:
        insights.append(f"**PM10 reading: {pm10:.1f} µg/m³.** Watch for dust or smoke and follow local air-quality advisories.")

    ozone = value_or_none(current.get("ozone"))
    if ozone is not None and ozone > 100:
        insights.append("**Ozone is elevated.** Consider reducing prolonged outdoor exertion if you notice irritation.")

    if len(insights) == 0:
        insights.append("Current readings are incomplete, so a reliable summary is not available. Please check again later.")
    insights.append("General educational information only; not medical advice.")
    return insights[:4]
def value_or_none(value: Any) -> float | None:
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def main() -> None:
    st.set_page_config(
        page_title="BreatheWise AI | Air Quality Assistant",
        page_icon="🌿",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(
        """
        <style>
        .main {background: #f5faf7;}
        .block-container {padding-top: 1.5rem; padding-bottom: 3rem; max-width: 1180px;}
        .hero {position: relative; overflow: hidden; padding: 2.4rem 2rem; border-radius: 26px; background: radial-gradient(circle at 88% 18%, rgba(255,255,255,.72), transparent 24%), linear-gradient(120deg,#dff4e9 0%,#e9f4f5 52%,#e8eefb 100%); border: 1px solid rgba(35,105,79,.12); box-shadow: 0 14px 38px rgba(24,75,55,.08); margin-bottom: 1.5rem;}
        .hero:after {content: "🌿"; position: absolute; right: 5%; bottom: -34px; font-size: clamp(6rem,18vw,12rem); opacity: .16; transform: rotate(-16deg); pointer-events: none;}
        .hero-kicker {display: inline-block; padding: .38rem .75rem; border-radius: 999px; background: rgba(255,255,255,.72); color: #236b50; font-size: .76rem; font-weight: 700; letter-spacing: .09em; text-transform: uppercase; margin-bottom: 1rem;}
        .hero h1 {margin: 0; color: #123d30; font-size: clamp(2.1rem,5vw,3.5rem); line-height: 1.08; letter-spacing: -.04em; font-weight: 800;}
        .hero p {max-width: 650px; margin: .9rem 0 0; color: #365e51; font-size: 1.08rem; line-height: 1.65;}
        .hero-note {margin-top: 1.25rem; color: #477064; font-size: .88rem; font-weight: 600;}
        @media (max-width: 640px) {.hero {padding: 1.65rem 1.25rem; border-radius: 20px;} .hero p {font-size: .98rem;}}
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <section class="hero">
          <div class="hero-kicker">Your everyday air-quality companion</div>
          <h1>Take a deeper breath.<br>Know the air around you.</h1>
          <p>
            Meet <strong>BreatheWise AI</strong> — a simple way to explore air-quality
            information across India, understand pollutant readings, and turn data
            into clearer everyday decisions.
          </p>
          <div class="hero-note">LIVE AIR-QUALITY DATA &nbsp;·&nbsp; CLEAR VISUAL INSIGHTS &nbsp;·&nbsp; AI-POWERED EXPLANATIONS</div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.header("📍 Choose a location")
        selected = st.selectbox("Popular Indian cities", PRESET_CITIES, index=0)
        custom_city = st.text_input(
            "Search any Indian place",
            placeholder="e.g. Madurai, Tamil Nadu",
            help="Enter a city, town or village. Add the state to narrow down similar names.",
        )
        city = custom_city.strip() or selected
        st.caption("Search covers locations indexed by Open-Meteo across India.")
        st.caption("Data source: Open-Meteo Air Quality API")
        st.divider()
        st.caption("Readings are indicative and may differ from local monitoring stations.")

    st.write("### Your local air-quality snapshot")
    if st.button("Check air quality", type="primary", use_container_width=True):
        st.session_state["requested_city"] = city

    requested_city = st.session_state.get("requested_city", city)

    try:
        with st.spinner(f"Searching India for {requested_city}..."):
            places = search_indian_places(requested_city)
        if not places:
            st.warning(
                "We couldn't find a matching place in the location database. "
                "Try adding the state name (for example, 'Madurai, Tamil Nadu') "
                "or search for a nearby larger town."
            )
            return

        def place_label(item: dict[str, Any]) -> str:
            parts = [
                item.get("name", ""),
                item.get("admin2", ""),
                item.get("admin1", ""),
                item.get("country", "India"),
            ]
            return ", ".join(dict.fromkeys(part for part in parts if part))

        if len(places) > 1:
            selected_index = st.selectbox(
                "Choose the correct matching place",
                options=list(range(len(places))),
                format_func=lambda index: place_label(places[index]),
                help="Check the district and state before selecting a result.",
            )
        else:
            selected_index = 0

        place = places[selected_index]
        place_name = place.get("name", requested_city)
        admin = place.get("admin1", "")
        district = place.get("admin2", "")
        country = place.get("country", "India")
        location_label = ", ".join(
            part for part in [place_name, district, admin, country] if part
        )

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
        st.subheader("🧠 BreatheWise instant insight")
        st.caption("Fast, on-screen guidance generated directly from the latest readings.")
        for insight in build_insights(current):
            st.markdown(f"- {insight}")

        with st.expander("Ask Gemini for a more detailed explanation"):
            st.caption("This optional AI explanation may take longer because it calls the Gemini service.")
            if st.button("Generate Gemini explanation", key="gemini_explain"):
                api_key = ""
                try:
                    api_key = st.secrets.get("GEMINI_API_KEY", "")
                except Exception:
                    api_key = ""
                if not api_key:
                    st.warning("Gemini API key is not configured in Streamlit Secrets.")
                else:
                    try:
                        from google import genai
                        from google.genai import types

                        # Bound the network wait so a stalled Gemini request cannot leave
                        # the dashboard showing an endless loading state.
                        client = genai.Client(
                            api_key=api_key,
                            http_options=types.HttpOptions(timeout=20000),
                        )
                        readings_summary = {
                            key: value_or_none(current.get(key))
                            for key in ["us_aqi", *POLLUTANTS.keys()]
                            if value_or_none(current.get(key)) is not None
                        }
                        prompt = (
                            "In at most 2 concise bullet points, explain these air-quality "
                            "readings in plain language and give general precautions. Do not "
                            "diagnose or add facts not present in the readings. End by saying "
                            "this is educational information, not medical advice. "
                            f"Location: {location_label}. Readings: {readings_summary}"
                        )
                        st.caption("Gemini is connecting. A short answer will appear progressively.")
                        response_area = st.empty()
                        streamed_parts: list[str] = []
                        response_stream = client.interactions.create(
                            model="gemini-3.6-flash",
                            input=prompt,
                            generation_config={"max_output_tokens": 120, "temperature": 0.2},
                            stream=True,
                        )
                        for event in response_stream:
                            if event.event_type == "step.delta":
                                delta = event.delta
                                # The Interactions API can stream thought/signature and
                                # other deltas too. Render only actual model text tokens.
                                if getattr(delta, "type", None) == "text":
                                    chunk = getattr(delta, "text", None)
                                    if chunk:
                                        streamed_parts.append(chunk)
                                        response_area.markdown("".join(streamed_parts))
                            elif event.event_type == "interaction.completed":
                                status = getattr(event.interaction, "status", "")
                                if status not in ("completed", ""):
                                    st.warning(
                                        f"Gemini finished with status: {status}. "
                                        "Your instant insights above are still available."
                                    )
                        if not streamed_parts:
                            response_area.empty()
                            st.info(
                                "Gemini connected but did not return a text explanation. "
                                "Your instant insights above are still available. Please try again."
                            )
                    except Exception as exc:
                        st.warning(
                            "Gemini did not respond within the connection window or is temporarily unavailable. "
                            "Your instant insights above are still available. Please try again shortly."
                        )
                        with st.expander("Technical details"):
                            st.code(str(exc))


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
