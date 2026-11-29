from app import aqi_category, build_insights, value_or_none


def test_aqi_category_boundaries():
    assert aqi_category(0)[0] == "Good"
    assert aqi_category(50)[0] == "Good"
    assert aqi_category(51)[0] == "Moderate"
    assert aqi_category(100)[0] == "Moderate"
    assert aqi_category(101)[0] == "Unhealthy for sensitive groups"
    assert aqi_category(151)[0] == "Unhealthy"
    assert aqi_category(201)[0] == "Very unhealthy"
    assert aqi_category(301)[0] == "Hazardous"


def test_missing_aqi_is_handled():
    assert aqi_category(None)[0] == "Unavailable"


def test_build_insights_includes_aqi_and_disclaimer():
    insights = build_insights({"us_aqi": 42, "pm2_5": 12})
    assert any("Overall AQI: Good" in item for item in insights)
    assert any("not medical advice" in item for item in insights)


def test_high_pm25_triggers_precaution():
    insights = build_insights({"pm2_5": 45})
    assert any("Fine particles are elevated" in item for item in insights)


def test_value_or_none():
    assert value_or_none("12.5") == 12.5
    assert value_or_none(None) is None
    assert value_or_none("not-a-number") is None
