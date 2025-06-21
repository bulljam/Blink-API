from secrets import token_urlsafe


def generate_short_code(length: int = 7) -> str:
    return token_urlsafe(length)[:length]
