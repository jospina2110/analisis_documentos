import requests
import time
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TG_BOT_TOKEN")
CHAT_ID = os.getenv("TG_CHAT_ID")

LAST_ALERT = {"key": None, "time": 0}
ANTI_SPAM_SECONDS = 10


def send_telegram_alert(message, image_path=None, key="default"):
    global LAST_ALERT

    if not BOT_TOKEN or not CHAT_ID:
        print("⚠️ Variables no cargadas (.env)")
        return False

    now = time.time()

    if LAST_ALERT["key"] == key and (now - LAST_ALERT["time"] < ANTI_SPAM_SECONDS):
        print("⛔ Anti-spam activo")
        return False

    # Reservar slot de tiempo antes del intento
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
                    timeout=15,
                )
        else:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
            r = requests.post(
                url,
                data={"chat_id": CHAT_ID, "text": message},
                timeout=5,
            )

        success = r.status_code == 200

        if not success:
            # Liberar slot si el envío falló
            LAST_ALERT["time"] = 0
            print(f"❌ Telegram error {r.status_code}: {r.text}")
        else:
            print(f"📤 Telegram OK ({r.status_code})")

        return success

    except requests.exceptions.Timeout:
        LAST_ALERT["time"] = 0
        print("❌ Error: timeout al contactar Telegram")
        return False

    except Exception as e:
        LAST_ALERT["time"] = 0
        print(f"❌ Error inesperado: {e}")
        return False
