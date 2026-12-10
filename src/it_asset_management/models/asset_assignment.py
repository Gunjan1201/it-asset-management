from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from it_asset_management.database.connection import Base

if TYPE_CHECKING:
    from it_asset_management.models.asset import Asset
    from it_asset_management.models.employee import Employee


class AssetAssignment(Base):
    """Database model representing an asset assignment."""

    __tablename__ = "asset_assignments"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
    )

    asset_id: Mapped[int] = mapped_column(
        ForeignKey("assets.id"),
        nullable=False,
    )

    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id"),
        nullable=False,
    )

    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )

    returned_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    asset: Mapped["Asset"] = relationship(
        back_populates="assignments",
    )

    employee: Mapped["Employee"] = relationship(
        back_populates="assignments",
    )

    __table_args__ = (
        Index("ix_asset_assignments_asset_id", "asset_id"),
        Index("ix_asset_assignments_employee_id", "employee_id"),
    )
