from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db_session
from app.schemas.link import LinkCreate, LinkResponse, LinkStatsResponse
from app.services.link_service import LinkService

router = APIRouter()


@router.post(
    "",
    response_model=LinkResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a short URL",
    description=(
        "Creates a new short URL with an optional custom alias and optional future "
        "expiration timestamp. Custom aliases must be 3 to 32 characters."
    ),
)
async def create_short_link(
    payload: LinkCreate,
    request: Request,
    db: Session = Depends(get_db_session),
) -> LinkResponse:
    service = LinkService(db)
    link = service.create_link(payload)
    return LinkResponse.model_validate(link.to_response_dict(base_url=str(request.base_url).rstrip("/")))


@router.get(
    "/{short_code}",
    response_model=LinkResponse,
    summary="Get short URL details",
    description="Returns full metadata for a short URL without redirecting the client.",
)
async def get_short_link(
    short_code: str,
    request: Request,
    db: Session = Depends(get_db_session),
) -> LinkResponse:
    service = LinkService(db)
    link = service.get_link(short_code)
    return LinkResponse.model_validate(link.to_response_dict(base_url=str(request.base_url).rstrip("/")))


@router.get(
    "/{short_code}/stats",
    response_model=LinkStatsResponse,
    summary="Get short URL statistics",
    description="Returns analytics-oriented statistics, including click count and status.",
)
async def get_short_link_stats(
    short_code: str, db: Session = Depends(get_db_session)
) -> LinkStatsResponse:
    service = LinkService(db)
    link = service.get_link(short_code)
    return LinkStatsResponse.model_validate(link)


@router.delete(
    "/{short_code}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Deactivate a short URL",
    description="Soft deletes a short URL by marking it inactive.",
)
async def deactivate_short_link(short_code: str, db: Session = Depends(get_db_session)) -> Response:
    service = LinkService(db)
    service.deactivate_link(short_code)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
