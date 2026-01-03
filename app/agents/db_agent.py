import re
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.meeting_model import Meeting

def parse_intent(text: str):
    t = text.lower().strip()

    # Specifics first
    if re.search(r"(review|retro)\s+meeting", t) or "review meeting" in t:
        return {"action": "list_by_type", "type": "review"}

    if "next week" in t:
        start = (datetime.utcnow() + timedelta(days=7)).date()
        end = start + timedelta(days=7)
        return {"action": "list_range", "start": start, "end": end}

    if "tomorrow" in t:
        return {"action": "list_by_date", "date": (datetime.utcnow() + timedelta(days=1)).date()}

    if "today" in t:
        return {"action": "list_by_date", "date": datetime.utcnow().date()}

    if re.search(r"(list|show).*(meeting|meetings)", t):
        return {"action": "list_all"}

    return {"action": "unknown"}

def execute_intent(db: Session, intent: dict):
    action = intent.get("action", "unknown")
    if action == "list_by_date":
        q = db.query(Meeting).filter(Meeting.date == intent["date"]).all()
        return [serialize(m) for m in q]
    if action == "list_range":
        q = db.query(Meeting).filter(Meeting.date >= intent["start"], Meeting.date < intent["end"]).all()
        return [serialize(m) for m in q]
    if action == "list_by_type":
        q = db.query(Meeting).filter(Meeting.type == intent["type"]).all()
        return [serialize(m) for m in q]
    if action == "list_all":
        q = db.query(Meeting).order_by(Meeting.date.asc()).all()
        return [serialize(m) for m in q]
    return {"message": "I couldn't understand the request."}

def serialize(m: Meeting):
    return {
        "id": m.id,
        "title": m.title,
        "type": m.type,
        "date": m.date.isoformat(),
        "start_time": m.start_time.isoformat() if m.start_time else None,
        "end_time": m.end_time.isoformat() if m.end_time else None,
        "attendees": m.attendees,
        "location": m.location,
    }