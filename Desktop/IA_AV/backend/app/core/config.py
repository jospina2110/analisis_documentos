import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    PROJECT_NAME = "IA_AV"
    VERSION = "1.0.0"

    # STORAGE
    UPLOAD_DIR = os.getenv("UPLOAD_DIR", "data/images")
    PROCESSED_DIR = os.getenv("PROCESSED_DIR", "data/processed")
    EVENTS_FILE = os.getenv("EVENTS_FILE", "data/events.json")

    # ESP32 AUTH
    DEVICE_API_KEY = os.getenv("DEVICE_API_KEY", "ESP32_OBRA_KEY_001")

    # JWT AUTH
    SECRET_KEY = os.getenv("SECRET_KEY", "super_secret_jwt_key_2026")
    ALGORITHM = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60))

    # ADMIN
    ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "Valdes21")

    # TELEGRAM
    TG_BOT_TOKEN = os.getenv("TG_BOT_TOKEN", "")
    TG_CHAT_ID = os.getenv("TG_CHAT_ID", "")

    # FRONTEND
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")


settings = Settings()
