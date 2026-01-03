import os
import requests
from datetime import datetime, timedelta

API_KEY = os.getenv("OPENWEATHER_API_KEY")
BASE_URL = os.getenv("OPENWEATHER_BASE_URL", "https://api.openweathermap.org/data/2.5")

def _check_key():
    if not API_KEY:
        raise RuntimeError("OPENWEATHER_API_KEY not set in environment")

def get_current_weather(city: str):
    _check_key()
    url = f"{BASE_URL}/weather?q={city}&appid={API_KEY}&units=metric"
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    return resp.json()

def get_forecast_weather(city: str, day: str):
    """
    Returns a single forecast item dict for tomorrow or yesterday (approximate for yesterday).
    """
    _check_key()
    url = f"{BASE_URL}/forecast?q={city}&appid={API_KEY}&units=metric"
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    now = datetime.utcnow()
    target_date = (now + timedelta(days=1)).date() if day == "tomorrow" else (now - timedelta(days=1)).date()

    candidates = data.get("list", [])
    # Prefer 12:00 or 15:00 UTC slots
    for item in candidates:
        dt = datetime.utcfromtimestamp(item["dt"])
        if dt.date() == target_date and dt.hour in (12, 15):
            return item

    # Fallback: closest future/past item for the target date
    best = None
    best_diff = timedelta(days=999)
    for item in candidates:
        dt = datetime.utcfromtimestamp(item["dt"])
        if dt.date() == target_date:
            diff = abs(dt - datetime.combine(target_date, datetime.min.time()))
            if diff < best_diff:
                best_diff = diff
                best = item

    return best or (candidates[0] if candidates else {})