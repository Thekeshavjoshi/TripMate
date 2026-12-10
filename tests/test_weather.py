import pytest

from tools.weather import get_weather_forecast


def test_weather_returns_forecast():
    result = get_weather_forecast("Tokyo", "December")

    assert result["city"] == "Tokyo"
    assert result["date_or_month"] == "December"
    assert result["source"] == "mock"
    assert "forecast" in result


def test_weather_city_is_case_insensitive():
    result = get_weather_forecast("tokyo", "December")

    assert result["city"] == "Tokyo"


def test_weather_rejects_unknown_city():
    with pytest.raises(ValueError, match="Weather data unavailable"):
        get_weather_forecast("Paris", "December")


def test_weather_rejects_empty_city():
    with pytest.raises(ValueError, match="City must be a non-empty string"):
        get_weather_forecast("", "December")


def test_weather_rejects_empty_month():
    with pytest.raises(ValueError, match="Date or month must be provided"):
        get_weather_forecast("Tokyo", "")