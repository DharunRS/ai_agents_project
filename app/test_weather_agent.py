import os
from dotenv import load_dotenv

# Load environment variables from .env before tests run
load_dotenv()

# Ensure API key is set
assert os.getenv("OPENWEATHER_API_KEY"), "OPENWEATHER_API_KEY not set in environment"

from app.agents.weather_agent import weather_agent
import pytest
from app.agents.weather_agent import weather_agent

def test_weather_today_chennai():
    query = "What is the weather in Chennai today?"
    result = weather_agent(query)
    assert "city" in result
    assert result["city"].lower() == "chennai"
    assert "temperature" in result
    assert "condition" in result

def test_weather_tomorrow_london():
    query = "What will the weather be like in London tomorrow?"
    result = weather_agent(query)
    assert "city" in result
    assert result["city"].lower() == "london"
    assert "temperature" in result
    assert "condition" in result

def test_weather_yesterday_bengaluru():
    query = "What was the weather in Bengaluru yesterday?"
    result = weather_agent(query)
    assert "city" in result
    assert result["city"].lower() == "bengaluru"
    assert "temperature" in result
    assert "condition" in result