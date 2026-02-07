from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
import json
import os
import dateparser

app = FastAPI(title="Campus Agent Prototype")

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

def load_json(filename):
    path = os.path.join(DATA_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

EVENTS = load_json("events.json")
FACILITIES = load_json("facilities.json")
BOOKINGS: List[Dict[str, Any]] = []


class Query(BaseModel):
    user: str
    text: str
    confirm: Optional[bool] = False


def simple_nlu(text: str) -> Dict[str, Any]:
    t = text.lower()
    intent = "unknown"
    if any(w in t for w in ["event", "seminar", "meetup", "schedule", "upcoming"]):
        intent = "events"
    if any(w in t for w in ["room", "lab", "auditorium", "availability", "available"]):
        intent = "facilities"
    if any(w in t for w in ["book", "reserve", "register", "booking"]):
        intent = "booking"

    # extract simple date/time using dateparser (best-effort)
    parsed_date = dateparser.parse(text, settings={"PREFER_DATES_FROM": "future"})

    entities = {}
    if parsed_date:
        entities["datetime"] = parsed_date.isoformat()

    # simple facility detection
    for f in FACILITIES:
        if f["name"].lower() in t or f["id"].lower() in t:
            entities["facility_id"] = f["id"]
            break

    return {"intent": intent, "entities": entities, "confidence": 0.85}


def check_availability(facility_id: str, start: datetime, end: datetime) -> Dict[str, Any]:
    # check open hours simplistically and existing bookings
    facility = next((f for f in FACILITIES if f["id"] == facility_id or f["name"] == facility_id), None)
    if not facility:
        return {"available": False, "reason": "unknown_facility"}

    # check overlapping bookings
    for b in BOOKINGS:
        if b["facility_id"] == facility_id:
            bstart = dateparser.parse(b["start"])
            bend = dateparser.parse(b["end"])
            if not (end <= bstart or start >= bend):
                return {"available": False, "reason": "conflict", "conflict": b}

    return {"available": True}


@app.post("/query")
def query(q: Query):
    nlu = simple_nlu(q.text)
    intent = nlu["intent"]
    entities = nlu["entities"]

    if intent == "events":
        return {"intent": intent, "results": EVENTS}

    if intent == "facilities":
        # return facility list or detail
        if "facility_id" in entities:
            fac = next((f for f in FACILITIES if f["id"] == entities["facility_id"]), None)
            return {"intent": intent, "facility": fac}
        return {"intent": intent, "facilities": FACILITIES}

    if intent == "booking":
        if "facility_id" not in entities or "datetime" not in entities:
            # ask for missing info
            return {"intent": intent, "requires": ["facility","datetime"], "message": "Please specify facility and date/time"}

        start = dateparser.parse(entities["datetime"])
        # naive default duration 2 hours
        end = start.replace(hour=(start.hour + 2) % 24)

        facility_id = entities["facility_id"]
        avail = check_availability(facility_id, start, end)
        if not avail.get("available"):
            return {"intent": intent, "available": False, "reason": avail.get("reason"), "details": avail.get("conflict")}

        provisional = {
            "id": f"P{len(BOOKINGS)+1:04d}",
            "user": q.user,
            "facility_id": facility_id,
            "start": start.isoformat(),
            "end": end.isoformat(),
            "status": "provisional"
        }

        # If user supplied confirm=True, finalize immediately
        if q.confirm:
            provisional["status"] = "confirmed"
            BOOKINGS.append(provisional)
            return {"intent": intent, "booking": provisional, "message": "Booking confirmed"}

        # otherwise ask for explicit confirmation
        return {"intent": intent, "booking": provisional, "requires_confirmation": True, "message": "Please confirm to finalize booking"}

    return {"intent": "unknown", "message": "I didn't understand — do you mean events, facilities, or booking?"}


@app.post("/confirm")
def confirm(booking: Dict[str, Any]):
    # finalize a provisional booking
    if booking.get("status") != "provisional":
        raise HTTPException(status_code=400, detail="Only provisional bookings can be confirmed")
    # idempotency: check if already present
    existing = next((b for b in BOOKINGS if b["id"] == booking["id"]), None)
    if existing:
        if existing["status"] == "confirmed":
            return {"message": "Already confirmed", "booking": existing}
        existing["status"] = "confirmed"
        return {"message": "Booking confirmed", "booking": existing}

    booking["status"] = "confirmed"
    BOOKINGS.append(booking)
    return {"message": "Booking confirmed", "booking": booking}
