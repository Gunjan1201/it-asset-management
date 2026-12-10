import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from it_asset_management.database.connection import Base
from it_asset_management.models.enums import AssetCategory, AssetStatus
from it_asset_management.schemas.asset import AssetCreate, AssetUpdate
from it_asset_management.services.asset_service import (
    create_asset,
    delete_asset,
    get_asset,
    get_assets,
    update_asset,
)


@pytest.fixture
def db_session(tmp_path):
    """Create an isolated temporary database for each test."""
    database_file = tmp_path / "test_assets.db"

    test_engine = create_engine(
        f"sqlite:///{database_file}",
    )

    Base.metadata.create_all(bind=test_engine)

    TestSession = sessionmaker(
        bind=test_engine,
        expire_on_commit=False,
    )

    with TestSession() as session:
        yield session

    test_engine.dispose()


def test_create_asset(db_session):
    asset_data = AssetCreate(
        asset_tag="IT-LAP-101",
        name="Dell Latitude 5440",
        category=AssetCategory.LAPTOP,
        manufacturer="Dell",
    )

    asset = create_asset(db_session, asset_data)

    assert asset.id is not None
    assert asset.asset_tag == "IT-LAP-101"
    assert asset.name == "Dell Latitude 5440"
    assert asset.category == AssetCategory.LAPTOP


def test_get_existing_asset(db_session):
    asset_data = AssetCreate(
        asset_tag="IT-LAP-102",
        name="HP EliteBook",
        category=AssetCategory.LAPTOP,
    )

    created_asset = create_asset(db_session, asset_data)

    retrieved_asset = get_asset(db_session, created_asset.id)

    assert retrieved_asset is not None
    assert retrieved_asset.id == created_asset.id
    assert retrieved_asset.name == "HP EliteBook"


def test_get_nonexistent_asset(db_session):
    asset = get_asset(db_session, 999)

    assert asset is None


def test_get_all_assets(db_session):
    first_asset = AssetCreate(
        asset_tag="IT-LAP-103",
        name="Dell Latitude",
        category=AssetCategory.LAPTOP,
    )

    second_asset = AssetCreate(
        asset_tag="IT-MON-103",
        name="Dell Monitor",
        category=AssetCategory.MONITOR,
    )

    create_asset(db_session, first_asset)
    create_asset(db_session, second_asset)

    assets = get_assets(db_session)

    assert len(assets) == 2


def test_filter_assets_by_category(db_session):
    create_asset(
        db_session,
        AssetCreate(
            asset_tag="IT-LAP-104",
            name="Dell Laptop",
            category=AssetCategory.LAPTOP,
        ),
    )

    create_asset(
        db_session,
        AssetCreate(
            asset_tag="IT-MON-104",
            name="Dell Monitor",
            category=AssetCategory.MONITOR,
        ),
    )

    assets = get_assets(
        db_session,
        category=AssetCategory.LAPTOP,
    )

    assert len(assets) == 1
    assert assets[0].category == AssetCategory.LAPTOP


def test_filter_assets_by_status(db_session):
    create_asset(
        db_session,
        AssetCreate(
            asset_tag="IT-LAP-105",
            name="Available Laptop",
            category=AssetCategory.LAPTOP,
            status=AssetStatus.AVAILABLE,
        ),
    )

    create_asset(
        db_session,
        AssetCreate(
            asset_tag="IT-LAP-106",
            name="Assigned Laptop",
            category=AssetCategory.LAPTOP,
            status=AssetStatus.ASSIGNED,
        ),
    )

    assets = get_assets(
        db_session,
        status=AssetStatus.ASSIGNED,
    )

    assert len(assets) == 1
    assert assets[0].name == "Assigned Laptop"


def test_search_assets(db_session):
    create_asset(
        db_session,
        AssetCreate(
            asset_tag="IT-LAP-107",
            name="Dell Latitude",
            category=AssetCategory.LAPTOP,
            manufacturer="Dell",
        ),
    )

    create_asset(
        db_session,
        AssetCreate(
            asset_tag="IT-LAP-108",
            name="HP EliteBook",
            category=AssetCategory.LAPTOP,
            manufacturer="HP",
        ),
    )

    assets = get_assets(
        db_session,
        search="Dell",
    )

    assert len(assets) == 1
    assert assets[0].manufacturer == "Dell"


def test_paginate_assets(db_session):
    for number in range(3):
        create_asset(
            db_session,
            AssetCreate(
                asset_tag=f"IT-LAP-{200 + number}",
                name=f"Laptop {number}",
                category=AssetCategory.LAPTOP,
            ),
        )

    assets = get_assets(
        db_session,
        skip=1,
        limit=1,
    )

    assert len(assets) == 1
    assert assets[0].name == "Laptop 1"


def test_update_asset(db_session):
    created_asset = create_asset(
        db_session,
        AssetCreate(
            asset_tag="IT-LAP-109",
            name="Dell Latitude",
            category=AssetCategory.LAPTOP,
            status=AssetStatus.AVAILABLE,
        ),
    )

    update_data = AssetUpdate(
        status=AssetStatus.ASSIGNED,
    )

    updated_asset = update_asset(
        db_session,
        created_asset.id,
        update_data,
    )

    assert updated_asset is not None
    assert updated_asset.status == AssetStatus.ASSIGNED
    assert updated_asset.name == "Dell Latitude"


def test_update_nonexistent_asset(db_session):
    updated_asset = update_asset(
        db_session,
        999,
        AssetUpdate(status=AssetStatus.ASSIGNED),
    )

    assert updated_asset is None


def test_delete_asset(db_session):
    created_asset = create_asset(
        db_session,
        AssetCreate(
            asset_tag="IT-LAP-110",
            name="Dell Latitude",
            category=AssetCategory.LAPTOP,
        ),
    )

    result = delete_asset(db_session, created_asset.id)

    assert result is True
    assert get_asset(db_session, created_asset.id) is None


def test_delete_nonexistent_asset(db_session):
    result = delete_asset(db_session, 999)

    assert result is False
