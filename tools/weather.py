
import logging

logger = logging.getLogger(__name__)

MOCK_WEATHER = {
    "tokyo": "Mock forecast: Seasonal conditions vary. Check local weather before travelling.",
    "bangkok": "Mock forecast: Generally warm conditions. Prepare for possible rain.",
    "barcelona": "Mock forecast: Mediterranean conditions. Pack according to the selected season.",
    "reykjavik": "Mock forecast: Cold and changeable conditions. Prepare for wind and rain.",
}


def get_weather_forecast(city: str, date_or_month: str) -> dict:
    """
    Return simulated weather information for a destination.

    This is mock data, not a live weather forecast.
    """

    if not isinstance(city, str) or not city.strip():
        raise ValueError("City must be a non-empty string.")

    if not isinstance(date_or_month, str) or not date_or_month.strip():
        raise ValueError("Date or month must be provided.")

    normalized_city = city.strip().lower()

    if normalized_city not in MOCK_WEATHER:
        raise ValueError(f"Weather data unavailable for: {city}")

    result = {
        "city": city.strip().title(),
        "date_or_month": date_or_month.strip(),
        "forecast": MOCK_WEATHER[normalized_city],
        "source": "mock",
    }

    logger.info(
        "Weather tool executed",
        extra={"event": "weather_lookup", **result},
    )

    return result
