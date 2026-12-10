
import pytest
from sqlalchemy import create_engine, inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from it_asset_management.database.connection import Base
from it_asset_management.models.asset import Asset
from it_asset_management.models.enums import AssetCategory, AssetStatus


def test_database_table_creation(tmp_path):
    database_file = tmp_path / "test_assets.db"
    test_engine = create_engine(
        f"sqlite:///{database_file}",
    )

    Base.metadata.create_all(bind=test_engine)

    inspector = inspect(test_engine)

    assert inspector.has_table("assets")

    test_engine.dispose()


def test_insert_and_retrieve_asset(tmp_path):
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
        asset = Asset(
            asset_tag="IT-LAP-001",
            name="Dell Latitude 5440",
            category=AssetCategory.LAPTOP,
            manufacturer="Dell",
            status=AssetStatus.AVAILABLE,
        )

        session.add(asset)
        session.commit()

        saved_asset = (
            session.query(Asset)
            .filter_by(
                asset_tag="IT-LAP-001",
            )
            .first()
        )

        assert saved_asset is not None
        assert saved_asset.name == "Dell Latitude 5440"
        assert saved_asset.category == AssetCategory.LAPTOP
        assert saved_asset.status == AssetStatus.AVAILABLE

    test_engine.dispose()


def test_duplicate_asset_tag_is_rejected(tmp_path):
    database_file = tmp_path / "test_assets.db"
    test_engine = create_engine(
        f"sqlite:///{database_file}",
    )

    Base.metadata.create_all(bind=test_engine)

    TestSession = sessionmaker(bind=test_engine)

    with TestSession() as session:
        first_asset = Asset(
            asset_tag="IT-LAP-002",
            name="Dell Laptop",
            category=AssetCategory.LAPTOP,
        )

        second_asset = Asset(
            asset_tag="IT-LAP-002",
            name="HP Laptop",
            category=AssetCategory.LAPTOP,
        )

        session.add(first_asset)
        session.commit()

        session.add(second_asset)

        with pytest.raises(IntegrityError):
            session.commit()

        session.rollback()

    test_engine.dispose()
