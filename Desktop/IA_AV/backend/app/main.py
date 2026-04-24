from fastapi import FastAPI
from app.api.routes.upload import router as upload_router
from dotenv import load_dotenv

load_dotenv()
app = FastAPI(title="AV SmartSite", version="0.1.0")

# Rutas
app.include_router(upload_router, prefix="/api")


@app.get("/")
def root():
    return {"status": "ok", "message": "SmartSite backend activo"}
