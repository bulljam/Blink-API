from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.dependencies import get_db_session
from app.schemas.health import HealthResponse

router = APIRouter()


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Returns service status and verifies database connectivity.",
)
async def health_check(db: Session = Depends(get_db_session)) -> HealthResponse:
    db.execute(text("SELECT 1"))
    return HealthResponse(status="ok")
