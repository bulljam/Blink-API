from datetime import UTC, datetime

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field, field_validator


class LinkCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "original_url": "https://example.com/blog/fastapi",
                "custom_alias": "fastapi-guide",
                "expires_at": "2026-12-31T23:59:59Z",
            }
        }
    )

    original_url: AnyHttpUrl = Field(
        ...,
        description="The destination URL to shorten.",
        examples=["https://example.com/blog/fastapi"],
    )
    custom_alias: str | None = Field(
        default=None,
        min_length=3,
        max_length=32,
        pattern=r"^[A-Za-z0-9_-]+$",
        description=(
            "Optional custom short code. Must be 3 to 32 characters and may contain "
            "letters, digits, hyphens, and underscores only."
        ),
        examples=["fastapi-guide"],
    )
    expires_at: datetime | None = Field(
        default=None,
        description="Optional future expiration timestamp in ISO 8601 format with timezone.",
        examples=["2026-12-31T23:59:59Z"],
    )

    @field_validator("expires_at")
    @classmethod
    def validate_expires_at(cls, value: datetime | None) -> datetime | None:
        if value is None:
            return value

        if value.tzinfo is None:
            raise ValueError("expires_at must be timezone-aware.")

        if value <= datetime.now(UTC):
            raise ValueError("expires_at must be in the future.")

        return value


class LinkResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "original_url": "https://example.com/blog/fastapi",
                "short_code": "fastapi-guide",
                "short_url": "http://127.0.0.1:8000/fastapi-guide",
                "click_count": 0,
                "expires_at": "2026-12-31T23:59:59Z",
                "is_active": True,
                "created_at": "2026-03-20T12:00:00Z",
                "updated_at": "2026-03-20T12:00:00Z",
            }
        },
    )

    id: int
    original_url: str
    short_code: str
    short_url: str
    click_count: int
    expires_at: datetime | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class LinkStatsResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "short_code": "fastapi-guide",
                "original_url": "https://example.com/blog/fastapi",
                "click_count": 12,
                "expires_at": "2026-12-31T23:59:59Z",
                "is_active": True,
                "created_at": "2026-03-20T12:00:00Z",
                "updated_at": "2026-03-20T13:15:00Z",
            }
        },
    )

    short_code: str
    original_url: str
    click_count: int
    expires_at: datetime | None
    is_active: bool
    created_at: datetime
    updated_at: datetime
