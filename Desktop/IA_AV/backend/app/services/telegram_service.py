import requests
import time
import os

BOT_TOKEN = os.getenv("8789581368:AAFT7sPZ-aoWMeKlw1lBNUath-JjfG-Ag9U")
CHAT_ID = os.getenv("6257589890")

LAST_ALERT = {"key": None, "time": 0}

ANTI_SPAM_SECONDS = 10


def send_telegram_alert(message, image_path=None, key="default"):
    global LAST_ALERT

    if not BOT_TOKEN or not CHAT_ID:
        print("⚠️ Falta configurar variables de entorno")
        return False

    now = time.time()

    # anti-spam inteligente
    if LAST_ALERT["key"] == key and (now - LAST_ALERT["time"] < ANTI_SPAM_SECONDS):
        print("⛔ Alerta bloqueada por anti-spam")
        return False

    LAST_ALERT["key"] = key
    LAST_ALERT["time"] = now

    try:
        if image_path and os.path.exists(image_path):
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"

            with open(image_path, "rb") as photo:
                r = requests.post(
                    url,
                    data={"chat_id": CHAT_ID, "caption": message},
                    files={"photo": photo},
                )
        else:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

            r = requests.post(url, data={"chat_id": CHAT_ID, "text": message})

        print("📤 Telegram response:", r.status_code, r.text)
        return r.status_code == 200

    except Exception as e:
        print("❌ Error Telegram:", e)
        return False
