from datetime import datetime, timedelta, time
from sqlalchemy.orm import Session
from app.models.meeting_model import Meeting
from app.services.weather_service import get_forecast_weather
from app.agents.weather_agent import is_good_weather_from_payload

def schedule_meeting_if_weather_good(db: Session, city: str, title: str = "Team Meeting"):
    # Check tomorrow's weather
    weather = get_forecast_weather(city, "tomorrow")

    # For meeting decision we need wind + weather.main — normalize if necessary
    normalized_current_like = _forecast_to_current_like(weather)
    good = is_good_weather_from_payload(normalized_current_like)

    if not good:
        reason = normalized_current_like.get("weather_desc", "Bad weather")
        return {
            "scheduled": False,
            "reason": f"Weather not suitable: {reason}",
            "weather": _safe_weather_summary(normalized_current_like),
        }

    tomorrow = (datetime.utcnow() + timedelta(days=1)).date()
    existing = db.query(Meeting).filter(Meeting.title == title, Meeting.date == tomorrow).first()
    if existing:
        return {
            "scheduled": False,
            "reason": "Already scheduled for tomorrow",
            "meeting_id": existing.id,
            "weather": _safe_weather_summary(normalized_current_like),
        }

    # Create meeting with default slot
    m = Meeting(
        title=title,
        type="team",
        date=tomorrow,
        start_time=time(11, 0),
        end_time=time(12, 0),
        attendees="team@company",
        location="Online",
    )
    db.add(m)
    db.commit()
    db.refresh(m)

    return {
        "scheduled": True,
        "meeting_id": m.id,
        "weather": _safe_weather_summary(normalized_current_like),
    }

def _forecast_to_current_like(item: dict):
    """
    Convert forecast item shape to a 'current-like' payload containing:
    weather.main, weather.description, wind.speed, main.temp
    """
    try:
        return {
            "weather": [{"main": item["weather"][0]["main"], "description": item["weather"][0]["description"]}],
            "main": {"temp": item["main"]["temp"]},
            "wind": {"speed": item["wind"]["speed"]},
            "weather_desc": item["weather"][0]["description"],
        }
    except Exception:
        return {"weather": [{"main": "unknown", "description": "unknown"}], "main": {"temp": 0}, "wind": {"speed": 100}}

def _safe_weather_summary(payload: dict):
    try:
        return {
            "desc": payload["weather"][0]["description"],
            "temp_c": payload["main"]["temp"],
            "wind_ms": payload["wind"]["speed"],
        }
    except Exception:
        return {"desc": "unknown", "temp_c": None, "wind_ms": None}