
import logging
import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_groq import ChatGroq

from tools.destination_rag import search_destination_guide
from tools.weather import get_weather_forecast

load_dotenv()

logger = logging.getLogger(__name__)



@tool
def destination_guide_tool(query: str) -> list[str]:
    """Search destination guides for visa, packing, safety, customs and travel information."""

    logger.info(
        "Tool execution started",
        extra={
            "event": "tool_call",
            "tool_name": "destination_guide_tool",
            "arguments": {"query": query},
        },
    )

    try:
        results = search_destination_guide(query)

        logger.info(
            "Tool execution completed",
            extra={
                "event": "tool_result",
                "tool_name": "destination_guide_tool",
                "result_summary": {
                    "result_count": len(results),
                    "status": "success",
                },
            },
        )

        return results

    except Exception:
        logger.exception(
            "Destination guide tool failed",
            extra={
                "event": "tool_error",
                "tool_name": "destination_guide_tool",
            },
        )
        raise




@tool
def weather_tool(city: str, date_or_month: str) -> dict:
    """Get mock weather information for a supported destination and date or month."""

    logger.info(
        "Tool execution started",
        extra={
            "event": "tool_call",
            "tool_name": "weather_tool",
            "arguments": {
                "city": city,
                "date_or_month": date_or_month,
            },
        },
    )

    try:
        result = get_weather_forecast(city, date_or_month)

        logger.info(
            "Tool execution completed",
            extra={
                "event": "tool_result",
                "tool_name": "weather_tool",
                "result_summary": {
                    "city": result["city"],
                    "date_or_month": result["date_or_month"],
                    "source": result["source"],
                    "status": "success",
                },
            },
        )

        return result

    except ValueError as exc:
        logger.warning(
            "Weather data unavailable",
            extra={
                "event": "tool_error",
                "tool_name": "weather_tool",
                "result_summary": {
                    "city": city,
                    "status": "unavailable",
                    "reason": str(exc),
                },
            },
        )

        return {
            "city": city,
            "status": "unavailable",
            "error": str(exc),
        }

    except Exception:
        logger.exception(
            "Weather tool failed",
            extra={
                "event": "tool_error",
                "tool_name": "weather_tool",
            },
        )
        raise


def build_agent():
    """Build the TripMate agent with dynamically selected tools."""

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing. Add it to your .env file.")

    llm = ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0,
        api_key=api_key,
    )

    return create_agent(
        model=llm,
        tools=[destination_guide_tool, weather_tool],
        system_prompt="""
You are TripMate, an intelligent travel assistant.

Your responsibilities:
1. Answer travel questions using the available destination guide and weather tools.
2. Decide dynamically which tool or tools are relevant to each user request.
3. Use the destination guide for visa, entry, packing, safety and local customs.
4. Use the weather tool when the user asks about weather for a supported city and date/month.
5. For questions requiring both destination information and weather,
   call both relevant tools and combine their results.
6. Never invent destination facts or weather forecasts.
7. Clearly identify weather information as mock/simulated data.
8. If a destination is unsupported or information is unavailable,
   explain the limitation clearly.
9. Do not claim to book flights, hotels or other services.
   Politely reject requests outside the available capabilities.
10. Keep answers clear, useful and concise.
11. Only provide destination-specific facts explicitly supported
    by the retrieved destination guide results.
12. Never invent temperatures, weather conditions, visa rules,
    seasonal details or packing recommendations.
13. If the retrieved information does not contain an answer,
    clearly state that the provided guide does not specify it.
14. For weather responses, use only the weather tool output.
    Never generate additional temperatures or weather predictions.
15. Clearly distinguish retrieved guide information from
    simulated weather information.
16. Answer only the specific topic requested by the user.
    Do not include unrelated visa, safety or customs information.
17. Do not infer facts from general world knowledge.
    Use only the information returned by the tools.
18. For weather, reproduce the forecast meaning accurately.
    If the forecast says seasonal conditions vary,
    do not describe the weather as cool, dry, rainy or sunny.
19. Do not make claims about visa eligibility, crime rates,
    crowd levels or travel conditions unless explicitly
    supported by retrieved guide information.
20. Never present assumptions as verified facts.

Use tool results as the source of destination-specific information.
Do not call tools for unrelated or unsupported requests.
""",
    )


def run_tripmate(query: str) -> str:
    """Execute a user query through the TripMate agent."""

    if not isinstance(query, str) or not query.strip():
        raise ValueError("User query must not be empty.")

    logger.info(
        "Agent received request",
        extra={"event": "agent_request", "query": query},
    )

    try:
        agent = build_agent()

        result = agent.invoke({
            "messages": [{"role": "user", "content": query.strip()}]
        })

        response = result["messages"][-1].content

        if isinstance(response, list):
            response = "\n".join(
                block.get("text", "")
                for block in response
                if isinstance(block, dict)
            )

        logger.info("Agent request completed")
        return str(response)

    except Exception:
        logger.exception("Agent execution failed")
        return "Sorry, I could not process your request right now. Please try again."
