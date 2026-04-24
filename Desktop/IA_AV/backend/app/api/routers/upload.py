from fastapi import APIRouter, Request
from app.services.image_service import save_raw_image

router = APIRouter()


@router.post("/upload")
async def upload_image(request: Request):
    try:
        body = await request.body()

        file_path = save_raw_image(body)

        return {"status": "success", "file_path": file_path}

    except Exception as e:
        return {"status": "error", "message": str(e)}
