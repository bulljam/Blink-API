from fastapi import status


class BlinkError(Exception):
    def __init__(self, message: str, code: str, status_code: int) -> None:
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(message)


class LinkNotFoundError(BlinkError):
    def __init__(self, short_code: str) -> None:
        super().__init__(
            message=f"Short URL '{short_code}' was not found.",
            code="link_not_found",
            status_code=status.HTTP_404_NOT_FOUND,
        )


class LinkInactiveError(BlinkError):
    def __init__(self, short_code: str) -> None:
        super().__init__(
            message=f"Short URL '{short_code}' is inactive.",
            code="link_inactive",
            status_code=status.HTTP_410_GONE,
        )


class LinkExpiredError(BlinkError):
    def __init__(self, short_code: str) -> None:
        super().__init__(
            message=f"Short URL '{short_code}' has expired.",
            code="link_expired",
            status_code=status.HTTP_410_GONE,
        )


class DuplicateAliasError(BlinkError):
    def __init__(self, short_code: str) -> None:
        super().__init__(
            message=f"The alias '{short_code}' is already in use.",
            code="duplicate_alias",
            status_code=status.HTTP_409_CONFLICT,
        )
