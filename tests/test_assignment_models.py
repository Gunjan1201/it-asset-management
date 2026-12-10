from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker

from it_asset_management.database.connection import Base
from it_asset_management.models.asset import Asset
from it_asset_management.models.asset_assignment import AssetAssignment
from it_asset_management.models.employee import Employee
from it_asset_management.models.enums import AssetCategory, AssetStatus


def test_employee_and_assignment_tables_are_created(tmp_path):
    database_file = tmp_path / "test_assignments.db"

    test_engine = create_engine(
        f"sqlite:///{database_file}",
    )

    Base.metadata.create_all(bind=test_engine)

    inspector = inspect(test_engine)

    assert inspector.has_table("employees")
    assert inspector.has_table("asset_assignments")
    assert inspector.has_table("assets")

    test_engine.dispose()


def test_create_employee_and_assign_asset(tmp_path):
    database_file = tmp_path / "test_assignments.db"

    test_engine = create_engine(
        f"sqlite:///{database_file}",
    )

    Base.metadata.create_all(bind=test_engine)

    TestSession = sessionmaker(
        bind=test_engine,
        expire_on_commit=False,
    )

    with TestSession() as session:
        employee = Employee(
            employee_number="EMP-1001",
            first_name="John",
            last_name="Smith",
            email="john.smith@company.com",
            department="Engineering",
            job_title="Software Engineer",
        )

        asset = Asset(
            asset_tag="IT-LAP-501",
            name="Dell Latitude 5450",
            category=AssetCategory.LAPTOP,
            manufacturer="Dell",
            status=AssetStatus.ASSIGNED,
        )

        session.add_all([employee, asset])
        session.commit()

        assignment = AssetAssignment(
            employee_id=employee.id,
            asset_id=asset.id,
            notes="Issued during employee onboarding.",
        )

        session.add(assignment)
        session.commit()

        saved_assignment = session.get(
            AssetAssignment,
            assignment.id,
        )

        assert saved_assignment is not None
        assert saved_assignment.employee.first_name == "John"
        assert saved_assignment.asset.asset_tag == "IT-LAP-501"
        assert saved_assignment.returned_at is None

    test_engine.dispose()


def test_employee_can_have_multiple_assignments(tmp_path):
    database_file = tmp_path / "test_assignments.db"

    test_engine = create_engine(
        f"sqlite:///{database_file}",
    )

    Base.metadata.create_all(bind=test_engine)

    TestSession = sessionmaker(
        bind=test_engine,
        expire_on_commit=False,
    )

    with TestSession() as session:
        employee = Employee(
            employee_number="EMP-1002",
            first_name="Sarah",
            last_name="Lee",
            email="sarah.lee@company.com",
            department="Finance",
        )

        first_asset = Asset(
            asset_tag="IT-LAP-502",
            name="Dell Laptop",
            category=AssetCategory.LAPTOP,
        )

        second_asset = Asset(
            asset_tag="IT-MON-502",
            name="Dell Monitor",
            category=AssetCategory.MONITOR,
        )

        session.add_all([employee, first_asset, second_asset])
        session.commit()

        first_assignment = AssetAssignment(
            employee_id=employee.id,
            asset_id=first_asset.id,
        )

        second_assignment = AssetAssignment(
            employee_id=employee.id,
            asset_id=second_asset.id,
        )

        session.add_all([first_assignment, second_assignment])
        session.commit()

        assert len(employee.assignments) == 2

    test_engine.dispose()
