from fastapi import FastAPI

from app.api.errors import register_exception_handlers
from app.api.router import api_router
from app.core.config import Settings, get_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    app_settings = settings or get_settings()

    app = FastAPI(
        title=app_settings.app_name,
        description=app_settings.app_description,
        version=app_settings.app_version,
        contact={
            "name": "Blink API",
            "url": "https://example.com/blink",
        },
    )

    register_exception_handlers(app)
    app.include_router(api_router)

    return app


app = create_app()
