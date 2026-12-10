from datetime import UTC, date, datetime
from decimal import Decimal

import pytest
from pydantic import ValidationError

from it_asset_management.models.enums import AssetCategory, AssetStatus
from it_asset_management.schemas.asset import (
    AssetCreate,
    AssetResponse,
    AssetUpdate,
)


def test_create_valid_asset():
    asset = AssetCreate(
        asset_tag="IT-LAP-001",
        name="Dell Latitude 5440",
        category=AssetCategory.LAPTOP,
        manufacturer="Dell",
        purchase_price=Decimal("1250.00"),
        status=AssetStatus.AVAILABLE,
    )

    assert asset.asset_tag == "IT-LAP-001"
    assert asset.category == AssetCategory.LAPTOP
    assert asset.purchase_price == Decimal("1250.00")


def test_asset_defaults():
    asset = AssetCreate(
        asset_tag="IT-MON-001",
        name="Dell Monitor",
        category=AssetCategory.MONITOR,
    )

    assert asset.status == AssetStatus.AVAILABLE
    assert asset.manufacturer is None


def test_asset_tag_cannot_be_too_short():
    with pytest.raises(ValidationError):
        AssetCreate(
            asset_tag="A",
            name="Dell Laptop",
            category=AssetCategory.LAPTOP,
        )


def test_asset_name_cannot_be_empty():
    with pytest.raises(ValidationError):
        AssetCreate(
            asset_tag="IT-LAP-002",
            name="",
            category=AssetCategory.LAPTOP,
        )


def test_invalid_asset_category():
    with pytest.raises(ValidationError):
        AssetCreate(
            asset_tag="IT-XYZ-001",
            name="Unknown Device",
            category="unknown",
        )


def test_negative_purchase_price_is_rejected():
    with pytest.raises(ValidationError):
        AssetCreate(
            asset_tag="IT-LAP-003",
            name="Dell Laptop",
            category=AssetCategory.LAPTOP,
            purchase_price=Decimal("-100"),
        )


def test_warranty_cannot_expire_before_purchase():
    with pytest.raises(ValidationError):
        AssetCreate(
            asset_tag="IT-LAP-004",
            name="Dell Laptop",
            category=AssetCategory.LAPTOP,
            purchase_date=date(2026, 5, 1),
            warranty_expiry=date(2025, 5, 1),
        )


def test_asset_update_allows_partial_data():
    update = AssetUpdate(
        status=AssetStatus.UNDER_REPAIR,
    )

    assert update.status == AssetStatus.UNDER_REPAIR
    assert update.name is None


def test_asset_response_from_attributes():
    class FakeAsset:
        id = 1
        asset_tag = "IT-LAP-005"
        name = "Dell Latitude"
        category = AssetCategory.LAPTOP
        manufacturer = "Dell"
        model_number = None
        serial_number = None
        purchase_price = Decimal("1200.00")
        purchase_date = None
        warranty_expiry = None
        status = AssetStatus.AVAILABLE
        description = None
        created_at = datetime.now(UTC)
        updated_at = datetime.now(UTC)

    response = AssetResponse.model_validate(FakeAsset())

    assert response.id == 1
    assert response.asset_tag == "IT-LAP-005"
    assert response.name == "Dell Latitude"
