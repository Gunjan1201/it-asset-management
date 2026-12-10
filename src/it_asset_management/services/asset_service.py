from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from it_asset_management.models.asset import Asset
from it_asset_management.models.enums import AssetCategory, AssetStatus
from it_asset_management.schemas.asset import AssetCreate, AssetUpdate


def create_asset(db: Session, asset_data: AssetCreate) -> Asset:
    """Create and save a new asset."""
    asset = Asset(**asset_data.model_dump())

    db.add(asset)
    db.commit()
    db.refresh(asset)

    return asset


def get_asset(db: Session, asset_id: int) -> Asset | None:
    """Retrieve an asset by its primary key."""
    return db.get(Asset, asset_id)


def get_assets(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    category: AssetCategory | None = None,
    status: AssetStatus | None = None,
    search: str | None = None,
) -> list[Asset]:
    """Retrieve assets with optional filters and pagination."""
    statement = select(Asset)

    if category is not None:
        statement = statement.where(Asset.category == category)

    if status is not None:
        statement = statement.where(Asset.status == status)

    if search and search.strip():
        search_term = f"%{search.strip()}%"
        statement = statement.where(
            or_(
                Asset.asset_tag.ilike(search_term),
                Asset.name.ilike(search_term),
                Asset.manufacturer.ilike(search_term),
            )
        )

    statement = statement.order_by(Asset.id).offset(skip).limit(limit)

    return list(db.scalars(statement).all())


def update_asset(
    db: Session,
    asset_id: int,
    asset_data: AssetUpdate,
) -> Asset | None:
    """Update an existing asset using only supplied fields."""
    asset = db.get(Asset, asset_id)

    if asset is None:
        return None

    update_data = asset_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(asset, field, value)

    db.commit()
    db.refresh(asset)

    return asset


def delete_asset(db: Session, asset_id: int) -> bool:
    """Delete an asset by ID. Return False if it does not exist."""
    asset = db.get(Asset, asset_id)

    if asset is None:
        return False

    db.delete(asset)
    db.commit()

    return True
