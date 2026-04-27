from fastapi import APIRouter, Request, Depends, HTTPException
from app.core.security import verify_device_api_key
from app.services.image_service import save_raw_image, build_image_url
from app.services.detector import detect_objects
from app.services.event_service import save_event
from app.services.telegram_service import (
    send_telegram_alert,
)  # ✅ importación corregida
from app.models.events import EventData, Event, UploadResponse  # ✅ modelos Pydantic

router = APIRouter()


# =========================
# LÓGICA DE ALERTAS
# =========================
def check_alerts(result: dict) -> list[str]:
    alerts = []
    persons = result.get("persons", 0)

    if persons > 0:
        alerts.append("👷 Persona detectada")

    if persons >= 3:
        alerts.append("🚨 Alta ocupación")

    if result.get("helmet_status") == "not_detected":
        alerts.append("⚠️ Casco no detectado")

    return alerts


# =========================
# ENDPOINT UPLOAD (ESP32)
# =========================
@router.post("/upload", response_model=UploadResponse)  # ✅ response_model tipado
async def upload_image(
    request: Request,
    device: dict = Depends(verify_device_api_key),
):
    """
    Endpoint protegido para dispositivos ESP32-CAM.
    Requiere header: X-API-Key: TU_API_KEY
    """
    # 1. Leer body (fuera del try para que el 400 no quede silenciado)
    image_bytes = await request.body()

    if not image_bytes:
        raise HTTPException(status_code=400, detail="No se recibió imagen")

    try:
        # 2. Guardar imagen raw
        file_path = save_raw_image(image_bytes)

        # 3. Detección IA
        result = detect_objects(file_path)

        # 4. Evaluar alertas
        alerts = check_alerts(result)

        # 5. URL pública de imagen procesada
        processed_image_url = build_image_url(result.get("processed_image", file_path))

        # 6. Construir y persistir evento con modelos Pydantic ✅
        event_data = EventData(
            device_id=device["device_id"],
            file=file_path,
            processed_image=processed_image_url,
            result=result,
            alerts=alerts,
        )
        event = Event(data=event_data)
        save_event(event.model_dump())

        # 7. Telegram (solo si hay alertas)
        if alerts:
            send_telegram_alert(
                message=(
                    f"🚨 ALERTA EN OBRA\n"
                    f"📍 Dispositivo: {device['device_id']}\n"
                    f"👷 Personas: {result.get('persons', 0)}\n"
                    f"🪖 Casco: {result.get('helmet_status', 'unknown')}\n"
                    f"⚠️ Alertas: {', '.join(alerts)}"
                ),
                image_path=result.get("processed_image", file_path),
                key=f"{device['device_id']}_alert",
            )

        # 8. Respuesta tipada ✅
        return UploadResponse(
            status="success",
            device_id=device["device_id"],
            persons=result.get("persons", 0),
            helmet_status=result.get("helmet_status", "not_implemented"),
            alerts=alerts,
            processed_image=processed_image_url,
            event_saved=True,
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
