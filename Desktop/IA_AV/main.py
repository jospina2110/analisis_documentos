from fastapi import FastAPI, File, UploadFile
import os
from datetime import datetime

app = FastAPI()

# Crear carpeta si no existe
os.makedirs("images", exist_ok=True)


@app.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"images/{timestamp}.jpg"

    contents = await file.read()

    with open(filename, "wb") as f:
        f.write(contents)

    return {"message": "Imagen recibida", "file": filename}


@app.get("/")
def root():
    return {"status": "backend activo"}
