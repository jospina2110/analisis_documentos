import json
import os
from datetime import datetime

EVENTS_FILE = "data/events.json"

os.makedirs("data", exist_ok=True)

# memoria para evitar spam
LAST_EVENT = {"key": None, "time": None}

ANTI_SPAM_SECONDS = 5  # tiempo mínimo entre eventos iguales


def save_event(data):
    global LAST_EVENT

    key = str(data)
    now = datetime.now()

    # evitar eventos duplicados muy seguidos
    if LAST_EVENT["key"] == key:
        if (
            LAST_EVENT["time"]
            and (now - LAST_EVENT["time"]).seconds < ANTI_SPAM_SECONDS
        ):
            return None

    LAST_EVENT["key"] = key
    LAST_EVENT["time"] = now

    event = {"timestamp": now.isoformat(), "data": data}

    # Crear archivo si no existe
    if not os.path.exists(EVENTS_FILE):
        with open(EVENTS_FILE, "w") as f:
            json.dump([], f)

    # Leer con protección
    try:
        with open(EVENTS_FILE, "r") as f:
            events = json.load(f)
    except:
        events = []

    events.append(event)

    # Guardar
    with open(EVENTS_FILE, "w") as f:
        json.dump(events, f, indent=2)

    return event
