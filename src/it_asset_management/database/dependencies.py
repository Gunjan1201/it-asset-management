from collections.abc import Generator

from sqlalchemy.orm import Session

from it_asset_management.database.connection import SessionLocal


def get_db() -> Generator[Session, None, None]:
    """Provide a database session and close it after use."""

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
