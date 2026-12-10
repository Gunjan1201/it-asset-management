from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import DateTime, create_engine, func, insert, select, text

from it_asset_management.database.connection import Base
from it_asset_management.database.connection import engine as postgres_engine
from it_asset_management.models.asset import Asset  # noqa: F401
from it_asset_management.models.asset_assignment import AssetAssignment  # noqa: F401
from it_asset_management.models.employee import Employee  # noqa: F401
from it_asset_management.models.user import User  # noqa: F401

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SQLITE_PATH = PROJECT_ROOT / "data" / "assets.db"


def normalize_row(table, row: dict) -> dict:
    """Normalize SQLite timestamps for PostgreSQL timezone-aware columns."""

    normalized = dict(row)

    for column in table.columns:
        value = normalized[column.name]

        if (
            isinstance(value, datetime)
            and isinstance(column.type, DateTime)
            and column.type.timezone
            and value.tzinfo is None
        ):
            normalized[column.name] = value.replace(tzinfo=UTC)

    return normalized


def migrate_data() -> None:
    """Transfer SQLite records into PostgreSQL safely."""

    if not SQLITE_PATH.exists():
        raise FileNotFoundError(f"SQLite database not found: {SQLITE_PATH}")

    if postgres_engine.dialect.name != "postgresql":
        raise RuntimeError("Target database must be PostgreSQL.")

    sqlite_engine = create_engine(
        f"sqlite:///{SQLITE_PATH}",
    )

    tables = Base.metadata.sorted_tables

    try:
        with sqlite_engine.connect() as source_conn:
            source_counts = {
                table.name: source_conn.execute(
                    select(func.count()).select_from(table)
                ).scalar_one()
                for table in tables
            }

            with postgres_engine.begin() as target_conn:
                target_counts = {
                    table.name: target_conn.execute(
                        select(func.count()).select_from(table)
                    ).scalar_one()
                    for table in tables
                }

                # Never append records to an already populated database.
                if any(target_counts.values()):
                    raise RuntimeError(
                        "Target PostgreSQL tables are not empty. Migration cancelled."
                    )

                for table in tables:
                    rows = source_conn.execute(select(table)).mappings().all()

                    if not rows:
                        continue

                    normalized_rows = [normalize_row(table, row) for row in rows]

                    target_conn.execute(
                        insert(table),
                        normalized_rows,
                    )

                # Synchronize PostgreSQL sequences with imported IDs.
                for table in tables:
                    if "id" not in table.columns:
                        continue

                    max_id = target_conn.execute(
                        select(func.max(table.c.id))
                    ).scalar_one()

                    sequence_name = target_conn.execute(
                        text("SELECT pg_get_serial_sequence(:table_name, 'id')"),
                        {"table_name": table.name},
                    ).scalar_one()

                    if sequence_name and max_id is not None:
                        target_conn.execute(
                            text(
                                "SELECT setval(:sequence_name, :last_value, :is_called)"
                            ),
                            {
                                "sequence_name": sequence_name,
                                "last_value": max_id,
                                "is_called": True,
                            },
                        )

                # Verify all transferred records before committing.
                for table in tables:
                    actual_count = target_conn.execute(
                        select(func.count()).select_from(table)
                    ).scalar_one()

                    expected_count = source_counts[table.name]

                    if actual_count != expected_count:
                        raise RuntimeError(
                            f"Record count mismatch for {table.name}: "
                            f"expected {expected_count}, "
                            f"received {actual_count}"
                        )

        print("Migration completed successfully.")

        for table in tables:
            print(f"{table.name}: {source_counts[table.name]} records transferred")

    finally:
        sqlite_engine.dispose()


if __name__ == "__main__":
    migrate_data()
