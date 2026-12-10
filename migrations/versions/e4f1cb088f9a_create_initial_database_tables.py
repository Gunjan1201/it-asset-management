
"""create initial database tables

Revision ID: e4f1cb088f9a
Revises:
Create Date: 2026-12-09 21:56:07.713493
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e4f1cb088f9a"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "assets",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("asset_tag", sa.String(length=30), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column(
            "category",
            sa.Enum(
                "LAPTOP",
                "DESKTOP",
                "MONITOR",
                "MOBILE",
                "PRINTER",
                "NETWORK",
                "ACCESSORY",
                "OTHER",
                name="assetcategory",
                native_enum=False,
            ),
            nullable=False,
        ),
        sa.Column("manufacturer", sa.String(length=50), nullable=True),
        sa.Column("model_number", sa.String(length=100), nullable=True),
        sa.Column("serial_number", sa.String(length=100), nullable=True),
        sa.Column("purchase_price", sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column("purchase_date", sa.Date(), nullable=True),
        sa.Column("warranty_expiry", sa.Date(), nullable=True),
        sa.Column(
            "status",
            sa.Enum(
                "AVAILABLE",
                "ASSIGNED",
                "UNDER_REPAIR",
                "RETIRED",
                "DISPOSED",
                name="assetstatus",
                native_enum=False,
            ),
            nullable=False,
        ),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index("ix_assets_asset_tag", "assets", ["asset_tag"], unique=True)
    op.create_index("ix_assets_id", "assets", ["id"], unique=False)

    op.create_table(
        "employees",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("employee_number", sa.String(length=30), nullable=False),
        sa.Column("first_name", sa.String(length=50), nullable=False),
        sa.Column("last_name", sa.String(length=50), nullable=False),
        sa.Column("email", sa.String(length=150), nullable=False),
        sa.Column("department", sa.String(length=100), nullable=True),
        sa.Column("job_title", sa.String(length=100), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index("ix_employees_email", "employees", ["email"], unique=True)
    op.create_index(
        "ix_employees_employee_number",
        "employees",
        ["employee_number"],
        unique=True,
    )
    op.create_index("ix_employees_id", "employees", ["id"], unique=False)

    op.create_table(
        "asset_assignments",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("asset_id", sa.Integer(), nullable=False),
        sa.Column("employee_id", sa.Integer(), nullable=False),
        sa.Column("assigned_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("returned_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["asset_id"], ["assets.id"]),
        sa.ForeignKeyConstraint(["employee_id"], ["employees.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_asset_assignments_asset_id",
        "asset_assignments",
        ["asset_id"],
        unique=False,
    )
    op.create_index(
        "ix_asset_assignments_employee_id",
        "asset_assignments",
        ["employee_id"],
        unique=False,
    )
    op.create_index(
        "ix_asset_assignments_id",
        "asset_assignments",
        ["id"],
        unique=False,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_asset_assignments_id", table_name="asset_assignments")
    op.drop_index("ix_asset_assignments_employee_id", table_name="asset_assignments")
    op.drop_index("ix_asset_assignments_asset_id", table_name="asset_assignments")
    op.drop_table("asset_assignments")

    op.drop_index("ix_employees_id", table_name="employees")
    op.drop_index("ix_employees_employee_number", table_name="employees")
    op.drop_index("ix_employees_email", table_name="employees")
    op.drop_table("employees")

    op.drop_index("ix_assets_id", table_name="assets")
    op.drop_index("ix_assets_asset_tag", table_name="assets")
    op.drop_table("assets")
