from collections.abc import AsyncGenerator

from sqlalchemy.orm import Session

from app.db.session import SessionLocal


async def get_db_session() -> AsyncGenerator[Session, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
