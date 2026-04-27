from fastapi import APIRouter
import json
import os

router = APIRouter()

EVENTS_FILE = "data/events.json"


def read_events():
    if not os.path.exists(EVENTS_FILE):
        return []

    try:
        with open(EVENTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []


@router.get("/events")
def get_events(limit: int = 30):
    events = read_events()
    return {"status": "success", "total": len(events), "events": events[-limit:]}


@router.get("/events/latest")
def get_latest():
    events = read_events()
    return {"status": "success", "event": events[-1] if events else None}


@router.delete("/events")
def clear():
    with open(EVENTS_FILE, "w") as f:
        json.dump([], f)

    return {"status": "cleared"}
