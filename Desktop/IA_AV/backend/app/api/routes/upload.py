from fastapi import APIRouter, Request
import os

from app.services.image_service import save_raw_image
from app.services.detector import detect_objects
from app.services.event_service import save_event
from app.services.alert_service import send_telegram

router = APIRouter()


# =========================
# UTIL: construir URL imagen
# =========================
def build_image_url(file_path: str):
    filename = os.path.basename(file_path)
    return f"http://127.0.0.1:8000/media/{filename}"


# =========================
# ALERTAS SIMPLES (reglas negocio)
# =========================
def check_alerts(result):
    alerts = []

    persons = result.get("persons", 0)
    helmet_status = result.get("helmet_status", "unknown")

    if persons > 0:
        alerts.append("👷 Persona detectada")

    if persons >= 3:
        alerts.append("🚨 Zona con alta ocupación")

    if helmet_status == "no_helmet":
        alerts.append("🪖 Persona sin casco")

    return alerts


# =========================
# ENDPOINT PRINCIPAL
# =========================
@router.post("/upload")
async def upload_image(request: Request):
    try:
        body = await request.body()

        # 1. guardar imagen raw
        file_path = save_raw_image(body)

        # 2. inferencia YOLO
        result = detect_objects(file_path)

        # 3. alertas
        alerts = check_alerts(result)

        # 4. imagen procesada (URL pública)
        processed_image_url = build_image_url(result.get("processed_image", file_path))

        # 5. guardar evento
        event = save_event(
            {
                "file": file_path,
                "result": result,
                "alerts": alerts,
                "processed_image": processed_image_url,
            }
        )

        # 6. Telegram solo si hay alertas
        if alerts:
            send_telegram(
                message=f"🚨 ALERTA OBRA\n👷 Personas: {result.get('persons', 0)}\n🪖 Casco: {result.get('helmet_status', 'unknown')}",
                image=result.get("processed_image"),
                key="alert_persons",
            )

        # 7. respuesta API
        return {
            "status": "success",
            "persons": result.get("persons", 0),
            "helmet_status": result.get("helmet_status", "unknown"),
            "alerts": alerts,
            "processed_image": processed_image_url,
            "event_saved": event is not None,
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}
