from it_asset_management.database.connection import Base, engine
from it_asset_management.models.asset import Asset  # noqa: F401
from it_asset_management.models.asset_assignment import (
    AssetAssignment,  # noqa: F401
)
from it_asset_management.models.employee import Employee  # noqa: F401


def initialize_database() -> None:
    """Create database tables that do not already exist."""
    Base.metadata.create_all(bind=engine)
