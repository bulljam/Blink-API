from fastapi import APIRouter, Depends, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.api.dependencies import get_db_session
from app.services.link_service import LinkService

router = APIRouter()


@router.get(
    "/{short_code}",
    status_code=status.HTTP_307_TEMPORARY_REDIRECT,
    summary="Redirect a short URL",
    description="Resolves a short code to the original URL, increments click count, and redirects.",
    responses={
        307: {"description": "Redirect to the original URL."},
        404: {"description": "Short code not found."},
        410: {"description": "Short code is inactive or expired."},
    },
    include_in_schema=True,
)
async def redirect_to_original_url(
    short_code: str, db: Session = Depends(get_db_session)
) -> RedirectResponse:
    service = LinkService(db)
    link = service.resolve_redirect(short_code)
    return RedirectResponse(url=link.original_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)
