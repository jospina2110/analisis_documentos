import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    PROJECT_NAME = "IA_AV"
    UPLOAD_DIR = os.getenv("UPLOAD_DIR", "data/images")


settings = Settings()
