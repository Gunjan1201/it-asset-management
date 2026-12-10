from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from it_asset_management.models.enums import AssetCategory, AssetStatus


class AssetBase(BaseModel):
    """Common fields shared by asset schemas."""

    asset_tag: str = Field(
        min_length=3,
        max_length=30,
        description="Unique company asset identifier",
    )

    name: str = Field(
        min_length=2,
        max_length=100,
    )

    category: AssetCategory

    manufacturer: str | None = Field(
        default=None,
        max_length=50,
    )

    model_number: str | None = Field(
        default=None,
        max_length=100,
    )

    serial_number: str | None = Field(
        default=None,
        max_length=100,
    )

    purchase_price: Decimal | None = Field(
        default=None,
        ge=0,
        decimal_places=2,
    )

    purchase_date: date | None = None

    warranty_expiry: date | None = None

    status: AssetStatus = AssetStatus.AVAILABLE

    description: str | None = Field(
        default=None,
        max_length=500,
    )

    location: str | None = Field(default=None, max_length=100)

    @model_validator(mode="after")
    def validate_dates(self):
        if (
            self.purchase_date is not None
            and self.warranty_expiry is not None
            and self.warranty_expiry < self.purchase_date
        ):
            raise ValueError("Warranty expiry cannot be before purchase date.")

        return self


class AssetCreate(AssetBase):
    """Schema used when creating an asset."""


class AssetUpdate(BaseModel):
    """Schema used when updating an existing asset."""

    name: str | None = Field(default=None, min_length=2, max_length=100)
    category: AssetCategory | None = None
    manufacturer: str | None = Field(default=None, max_length=50)
    model_number: str | None = Field(default=None, max_length=100)
    serial_number: str | None = Field(default=None, max_length=100)
    purchase_price: Decimal | None = Field(default=None, ge=0, decimal_places=2)
    purchase_date: date | None = None
    warranty_expiry: date | None = None
    status: AssetStatus | None = None
    description: str | None = Field(default=None, max_length=500)
    location: str | None = Field(default=None, max_length=100)

    @model_validator(mode="after")
    def validate_non_nullable_fields(self):
        required_fields = ("name", "category", "status")

        for field in required_fields:
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null.")

        return self


class AssetResponse(AssetBase):
    """Schema returned when retrieving an asset."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
