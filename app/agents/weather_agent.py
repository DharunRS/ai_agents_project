from app.services.weather_service import (
    get_current_weather,
    get_forecast_weather,
)

def weather_agent(query: str):
    q = query.lower()

    # Very simple extraction: split on 'in' and take the last token
    # Example: "What's the weather in Chennai tomorrow?"
    if "in" in q:
        city = q.split("in", 1)[-1].replace("?", "").strip()
        # If extra words after city (e.g., 'tomorrow'), trim by common markers
        for marker in [" today", " tomorrow", " yesterday"]:
            if marker in city:
                city = city.split(marker)[0].strip()
    else:
        return {"error": "City not found in query. Try 'weather in <city> <day>'."}

    # Determine day
    if "tomorrow" in q:
        day = "tomorrow"
        weather = get_forecast_weather(city, "tomorrow")
    elif "yesterday" in q:
        day = "yesterday"
        weather = get_forecast_weather(city, "yesterday")  # uses forecast for simplicity
    else:
        day = "today"
        weather = get_current_weather(city)

    if not weather or "weather" not in weather:
        # In case of API error shape mismatch (forecast returns item instead of full current schema)
        # Normalize forecast item shape if needed
        normalized = _normalize_forecast_item(weather)
        if normalized:
            temp = normalized["temp"]
            condition = normalized["description"]
            return {"city": city.title(), "day": day, "temperature": f"{temp}°C", "condition": condition}
        return {"error": "Unable to fetch weather. Check city name or API key."}

    temp = weather["main"]["temp"]
    condition = weather["weather"][0]["description"]

    return {
        "city": city.title(),
        "day": day,
        "temperature": f"{temp}°C",
        "condition": condition
    }

def _normalize_forecast_item(item: dict | None):
    if not item:
        return None
    try:
        temp = item["main"]["temp"]
        condition = item["weather"][0]["description"]
        return {"temp": temp, "description": condition}
    except Exception:
        return None

def is_good_weather_from_payload(payload: dict) -> bool:
    """
    Decide good/bad weather. Accepts normalized current weather payload (OpenWeather 'weather' + 'wind').
    Fallback returns False on malformed payload.
    """
    try:
        condition = payload["weather"][0]["main"].lower()
        wind = payload["wind"]["speed"]
        return condition in ["clear", "clouds"] and wind < 8
    except Exception:
        return False