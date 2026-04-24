from fastapi import APIRouter, Request

from app.services.image_service import save_raw_image
from app.services.detector import detect_objects
from app.services.event_service import save_event
from app.services.alert_service import send_telegram

router = APIRouter()


def check_alerts(result):
    alerts = []

    persons = result["persons"]

    if persons > 0:
        alerts.append("Persona detectada")

    if persons >= 3:
        alerts.append("Zona con alta ocupación")

    return alerts


@router.post("/upload")
async def upload_image(request: Request):
    try:
        body = await request.body()

        # 1. guardar imagen
        file_path = save_raw_image(body)

        # 2. detectar
        result = detect_objects(file_path)

        # 3. alertas
        alerts = check_alerts(result)

        # 4. evento
        event = save_event({"file": file_path, "result": result, "alerts": alerts})

        # 5. Telegram SOLO si hay alerta
        if alerts:
            send_telegram(
                f"🚨 Persona detectada: {result['persons']}",
                image=result["processed_image"],
                key="person_alert",
            )

        return {
            "status": "success",
            "persons": result["persons"],
            "alerts": alerts,
            "event_saved": event is not None,
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}
