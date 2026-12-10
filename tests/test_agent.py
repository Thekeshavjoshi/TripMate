from unittest.mock import patch

from agent.graph import run_tripmate
import pytest
from unittest.mock import patch

from agent.graph import run_tripmate, weather_tool

def test_agent_handles_single_tool_query():
    with patch("agent.graph.build_agent") as mock_build_agent:
        mock_agent = mock_build_agent.return_value
        mock_agent.invoke.return_value = {
            "messages": [
                type("Message", (), {"content": "Tokyo packing information"})()
            ]
        }

        response = run_tripmate("What should I pack for Tokyo?")

        assert "Tokyo packing information" in response
        mock_agent.invoke.assert_called_once()


def test_agent_handles_empty_query():
    import pytest

    with pytest.raises(ValueError, match="User query must not be empty"):
        run_tripmate("")

from tools.destination_rag import search_destination_guide
from tools.weather import get_weather_forecast


def test_multi_tool_integration():
    guide_results = search_destination_guide(
        "What should I pack for Tokyo?"
    )

    weather_result = get_weather_forecast(
        "Tokyo",
        "December"
    )

    assert len(guide_results) > 0
    assert any("Tokyo" in item for item in guide_results)
    assert weather_result["city"] == "Tokyo"
    assert weather_result["source"] == "mock"

def test_weather_tool_handles_unexpected_failure():
    with patch(
        "agent.graph.get_weather_forecast",
        side_effect=RuntimeError("Simulated weather service failure")
    ):
        with pytest.raises(
            RuntimeError,
            match="Simulated weather service failure"
        ):
            weather_tool.invoke({
                "city": "Tokyo",
                "date_or_month": "December"
            })

def test_agent_rejects_out_of_scope_request():
    with patch("agent.graph.build_agent") as mock_build_agent:
        mock_agent = mock_build_agent.return_value
        mock_agent.invoke.return_value = {
            "messages": [
                type(
                    "Message",
                    (),
                    {
                        "content": (
                            "I cannot help with booking flights."
                        )
                    },
                )()
            ]
        }

        response = run_tripmate(
            "Can you book a flight from Indore to Tokyo?"
        )

        assert "cannot help" in response.lower()
        mock_agent.invoke.assert_called_once()

def test_agent_asks_for_missing_weather_date():
    with patch("agent.graph.build_agent") as mock_build_agent:
        mock_agent = mock_build_agent.return_value
        mock_agent.invoke.return_value = {
            "messages": [
                type(
                    "Message",
                    (),
                    {
                        "content": "Which month are you planning to visit Tokyo?"
                    },
                )()
            ]
        }

        response = run_tripmate(
            "What is the weather forecast for Tokyo?"
        )

        assert "month" in response.lower()
        mock_agent.invoke.assert_called_once()