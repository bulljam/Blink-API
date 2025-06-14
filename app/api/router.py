from fastapi import APIRouter

from app.api.routes import health, links, redirect

api_router = APIRouter()
api_router.include_router(health.router, tags=["Health"])
api_router.include_router(links.router, prefix="/api/v1/links", tags=["Links"])
api_router.include_router(redirect.router, tags=["Redirect"])
