from datetime import UTC, datetime
from secrets import token_urlsafe

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import (
    DuplicateAliasError,
    LinkExpiredError,
    LinkInactiveError,
    LinkNotFoundError,
)
from app.models.short_url import ShortURL
from app.schemas.link import LinkCreate


class LinkService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.settings = get_settings()

    def create_link(self, payload: LinkCreate) -> ShortURL:
        short_code = payload.custom_alias or self._generate_unique_short_code()

        if payload.custom_alias and self._get_by_short_code(payload.custom_alias):
            raise DuplicateAliasError(payload.custom_alias)

        link = ShortURL(
            original_url=str(payload.original_url),
            short_code=short_code,
            expires_at=payload.expires_at,
        )

        self.db.add(link)
        return self._commit_or_raise_duplicate(link)

    def get_link(self, short_code: str) -> ShortURL:
        link = self._get_by_short_code(short_code)
        if not link:
            raise LinkNotFoundError(short_code)
        return link

    def get_active_link(self, short_code: str) -> ShortURL:
        link = self.get_link(short_code)
        if not link.is_active:
            raise LinkInactiveError(short_code)
        if link.is_expired():
            raise LinkExpiredError(short_code)
        return link

    def resolve_redirect(self, short_code: str) -> ShortURL:
        link = self.get_active_link(short_code)
        link.click_count += 1
        link.updated_at = datetime.now(UTC)
        self.db.add(link)
        self.db.commit()
        self.db.refresh(link)
        return link

    def deactivate_link(self, short_code: str) -> ShortURL:
        link = self.get_link(short_code)
        if not link.is_active:
            return link

        link.is_active = False
        link.updated_at = datetime.now(UTC)
        self.db.add(link)
        self.db.commit()
        self.db.refresh(link)
        return link

    def _generate_unique_short_code(self) -> str:
        for _ in range(10):
            short_code = token_urlsafe(self.settings.short_code_length)[: self.settings.short_code_length]
            if self._get_by_short_code(short_code) is None:
                return short_code
        raise RuntimeError("Unable to generate a unique short code after multiple attempts.")

    def _get_by_short_code(self, short_code: str) -> ShortURL | None:
        return self.db.query(ShortURL).filter(ShortURL.short_code == short_code).one_or_none()

    def _commit_or_raise_duplicate(self, link: ShortURL) -> ShortURL:
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise DuplicateAliasError(link.short_code) from exc

        self.db.refresh(link)
        return link
