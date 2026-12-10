from it_asset_management.database.connection import Base, engine


def initialize_database() -> None:
    """Create database tables that do not already exist."""

    Base.metadata.create_all(bind=engine)
