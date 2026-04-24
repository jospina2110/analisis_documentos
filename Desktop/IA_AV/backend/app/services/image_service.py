import os
from datetime import datetime

UPLOAD_DIR = "data/images"

os.makedirs(UPLOAD_DIR, exist_ok=True)


def save_raw_image(image_bytes: bytes):
    filename = datetime.now().strftime("%Y%m%d_%H%M%S") + ".jpg"
    path = os.path.join(UPLOAD_DIR, filename)

    with open(path, "wb") as f:
        f.write(image_bytes)

    return path
