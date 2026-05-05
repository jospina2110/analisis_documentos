from fastapi import APIRouter

from app.api.middleware.metrics import get_metrics

router = APIRouter(tags=["Health"])


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/metrics")
def metrics() -> dict:
    return get_metrics()

