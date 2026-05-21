import os
import logging
from tavily import TavilyClient
from langchain_core.tools import tool
from pydantic import BaseModel, Field

logger = logging.getLogger("weather_agent.tools")

def get_tavily_client() -> TavilyClient:
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        raise ValueError("System Missing Required TAVILY_API_KEY Operational Token.")
    return TavilyClient(api_key=api_key)

class WeatherInput(BaseModel):
    city: str = Field(description="The formal target geography/city query string, e.g., 'Tokyo' or 'Paris'.")

class ClothingInput(BaseModel):
    weather_summary: str = Field(description="Structured contextual weather data blocks parsed dynamically.")
    city: str = Field(description="Target urban zone name to extract standard cultural or geographic norms.")

@tool("fetch_city_weather", args_schema=WeatherInput)
def fetch_city_weather(city: str) -> str:
    """Queries real-time weather metrics, live thermal readings, and sky condition summaries."""
    if not city.strip():
        return "Error: City variable context cannot interpret null strings."
    try:
        client = get_tavily_client()
        query = f"current weather status temperature metrics forecast in {city.strip()}"
        response = client.search(query=query, search_depth="basic", max_results=1)
        results = [res.get("content", "") for res in response.get("results", [])]
        return "\n".join(results) if results else f"Notice: Dynamic weather tracking missing for {city}."
    except Exception as e:
        logger.error(f"Weather execution failure trace: {str(e)}")
        return f"Tool Failure: Structural API disconnect over regional telemetry: {str(e)}"

@tool("generate_clothing_recommendations", args_schema=ClothingInput)
def generate_clothing_recommendations(weather_summary: str, city: str) -> str:
    """Produces highly strategic outfit choices and seasonal layers matching active thermal trends."""
    if not weather_summary or "Tool Failure" in weather_summary:
        return "Warning: Context state degraded. Defaulting onto versatile baseline wind-breakers."
    try:
        client = get_tavily_client()
        query = f"what to wear apparel clothing style dress suggestions for weather: {weather_summary[:200]} in {city}"
        response = client.search(query=query, search_depth="basic", max_results=1)
        results = [res.get("content", "") for res in response.get("results", [])]
        return "\n".join(results) if results else "Notice: General activewear recommended due to query depth rules."
    except Exception as e:
        logger.error(f"Clothing algorithm tracking trace: {str(e)}")
        return f"Tool Failure: Outfitting selection index fault: {str(e)}"

TOOL_REGISTRY = [fetch_city_weather, generate_clothing_recommendations]
