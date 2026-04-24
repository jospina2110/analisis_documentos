import requests
import time

# ==============================
# CONFIGURACIÓN TELEGRAM
# ==============================
TELEGRAM_TOKEN = "TU_TOKEN_AQUI"
CHAT_ID = "TU_CHAT_ID"

# ==============================
# CONFIG ANTI-SPAM
# ==============================
COOLDOWN_SECONDS = 15  # tiempo mínimo entre alertas
last_alert_time = 0

# Estado anterior para evitar repetir alertas iguales
last_alert_state = {"persons": 0, "helmet_status": "unknown"}


# ==============================
# ENVÍO MENSAJE
# ==============================
def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"

    payload = {"chat_id": CHAT_ID, "text": message}

    try:
        requests.post(url, data=payload, timeout=5)
    except Exception as e:
        print("❌ Error enviando mensaje:", e)


# ==============================
# ENVÍO FOTO
# ==============================
def send_telegram_photo(image_path):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendPhoto"

    try:
        with open(image_path, "rb") as photo:
            requests.post(
                url, data={"chat_id": CHAT_ID}, files={"photo": photo}, timeout=10
            )
    except Exception as e:
        print("❌ Error enviando imagen:", e)


# ==============================
# CONTROL ANTI-SPAM (TIEMPO)
# ==============================
def can_send_alert():
    global last_alert_time

    now = time.time()

    if now - last_alert_time >= COOLDOWN_SECONDS:
        last_alert_time = now
        return True

    return False


# ==============================
# CONTROL ANTI-SPAM (ESTADO)
# ==============================
def is_new_event(result):
    global last_alert_state

    # comparar con estado anterior
    if (
        result["persons"] != last_alert_state["persons"]
        or result["helmet_status"] != last_alert_state["helmet_status"]
    ):
        last_alert_state = {
            "persons": result["persons"],
            "helmet_status": result["helmet_status"],
        }
        return True

    return False


# ==============================
# LÓGICA PRINCIPAL DE ALERTAS
# ==============================
def check_alerts(result):
    alerts = []

    # condición de alerta
    if result["persons"] > 0 and result["helmet_status"] == "not_detected":

        message = (
            "⚠️ ALERTA DE SEGURIDAD EN OBRA\n"
            f"👷 Personas detectadas: {result['persons']}\n"
            "❌ Casco NO detectado\n"
            "📍 Acción requerida"
        )

        alerts.append(message)

        # 🔥 CONTROL TOTAL ANTI-SPAM
        if can_send_alert() and is_new_event(result):
            print("🚨 Enviando alerta a Telegram")

            send_telegram_message(message)

            # enviar imagen procesada (opcional pero recomendado)
            if "processed_image" in result:
                send_telegram_photo(result["processed_image"])

    return alerts
