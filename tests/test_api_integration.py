
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from it_asset_management.database.connection import Base
from it_asset_management.database.dependencies import get_db
from it_asset_management.main import app


@pytest.fixture
def client(tmp_path) -> Generator[TestClient, None, None]:
    """Provide an authenticated API client with an isolated test database."""

    database_file = tmp_path / "test_api.db"

    test_engine = create_engine(
        f"sqlite:///{database_file}",
        connect_args={"check_same_thread": False},
    )

    Base.metadata.create_all(bind=test_engine)

    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        expire_on_commit=False,
    )

    def override_get_db() -> Generator[Session, None, None]:
        with TestSessionLocal() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db

    test_client = TestClient(app)

    # Register a test user.
    registration_response = test_client.post(
        "/api/v1/users/register",
        json={
            "email": "testuser@example.com",
            "full_name": "Test User",
            "password": "TestPassword123!",
        },
    )

    assert registration_response.status_code == 201

    # Log in and retrieve an access token.
    login_response = test_client.post(
        "/api/v1/users/login",
        data={
            "username": "testuser@example.com",
            "password": "TestPassword123!",
        },
    )

    assert login_response.status_code == 200

    access_token = login_response.json()["access_token"]

    # Authenticate all subsequent API requests.
    test_client.headers.update(
        {"Authorization": f"Bearer {access_token}"}
    )

    yield test_client

    app.dependency_overrides.clear()
    test_engine.dispose()


def create_employee(client: TestClient) -> int:
    """Create a test employee and return the generated ID."""

    response = client.post(
        "/api/v1/employees/",
        json={
            "employee_number": "EMP-4001",
            "first_name": "John",
            "last_name": "Smith",
            "email": "john.smith@company.com",
            "department": "IT",
            "job_title": "IT Technician",
            "is_active": True,
        },
    )

    assert response.status_code == 201

    return response.json()["id"]


def create_asset(client: TestClient) -> int:
    """Create a test asset and return the generated ID."""

    response = client.post(
        "/api/v1/assets/",
        json={
            "asset_tag": "IT-LAP-801",
            "name": "Dell Latitude 5450",
            "category": "laptop",
            "manufacturer": "Dell",
            "model_number": "Latitude 5450",
            "serial_number": "SN-801",
            "purchase_price": 1250.00,
            "status": "available",
        },
    )

    assert response.status_code == 201

    return response.json()["id"]


def test_complete_asset_assignment_lifecycle(client: TestClient):
    """Test employee creation, assignment, return, and reassignment."""

    employee_id = create_employee(client)
    asset_id = create_asset(client)

    # Assign the asset to the employee.
    assignment_response = client.post(
        "/api/v1/assignments/",
        json={
            "asset_id": asset_id,
            "employee_id": employee_id,
            "notes": "Issued during onboarding.",
        },
    )

    assert assignment_response.status_code == 201

    assignment_id = assignment_response.json()["id"]

    assert assignment_response.json()["returned_at"] is None

    # Confirm the asset status changed to assigned.
    asset_response = client.get(f"/api/v1/assets/{asset_id}")

    assert asset_response.status_code == 200
    assert asset_response.json()["status"] == "assigned"

    # Confirm the assignment appears in active assignment history.
    active_response = client.get(
        "/api/v1/assignments/",
        params={"active_only": True},
    )

    assert active_response.status_code == 200
    assert len(active_response.json()) == 1

    # Attempting another assignment should fail.
    duplicate_response = client.post(
        "/api/v1/assignments/",
        json={
            "asset_id": asset_id,
            "employee_id": employee_id,
        },
    )

    assert duplicate_response.status_code == 409

    # Return the asset.
    return_response = client.post(
        f"/api/v1/assignments/{assignment_id}/return"
    )

    assert return_response.status_code == 200
    assert return_response.json()["returned_at"] is not None

    # Confirm the asset is available again.
    asset_response = client.get(f"/api/v1/assets/{asset_id}")

    assert asset_response.status_code == 200
    assert asset_response.json()["status"] == "available"

    # Returning the same assignment again should fail.
    second_return_response = client.post(
        f"/api/v1/assignments/{assignment_id}/return"
    )

    assert second_return_response.status_code == 409

    # Assign the returned asset again.
    reassignment_response = client.post(
        "/api/v1/assignments/",
        json={
            "asset_id": asset_id,
            "employee_id": employee_id,
            "notes": "Reassigned after return.",
        },
    )

    assert reassignment_response.status_code == 201
    assert reassignment_response.json()["id"] != assignment_id

    # Confirm there is one active assignment.
    active_response = client.get(
        "/api/v1/assignments/",
        params={"active_only": True},
    )

    assert active_response.status_code == 200
    assert len(active_response.json()) == 1


def test_inactive_employee_cannot_receive_asset(client: TestClient):
    """Verify that deactivated employees cannot receive new assets."""

    employee_id = create_employee(client)
    asset_id = create_asset(client)

    # Deactivate the employee through the API.
    update_response = client.patch(
        f"/api/v1/employees/{employee_id}",
        json={"is_active": False},
    )

    assert update_response.status_code == 200
    assert update_response.json()["is_active"] is False

    # Attempt to assign an asset to the inactive employee.
    assignment_response = client.post(
        "/api/v1/assignments/",
        json={
            "asset_id": asset_id,
            "employee_id": employee_id,
        },
    )

    assert assignment_response.status_code == 400
    assert (
        assignment_response.json()["detail"]
        == "Cannot assign an asset to an inactive employee."
    )


def test_duplicate_employee_is_rejected(client: TestClient):
    """Verify that duplicate employee records are rejected."""

    create_employee(client)

    duplicate_response = client.post(
        "/api/v1/employees/",
        json={
            "employee_number": "EMP-4001",
            "first_name": "Alex",
            "last_name": "Brown",
            "email": "alex.brown@company.com",
            "department": "Finance",
        },
    )

    assert duplicate_response.status_code == 409


def test_employee_can_be_retrieved_and_filtered(client: TestClient):
    """Verify employee retrieval and active employee filtering."""

    employee_id = create_employee(client)

    # Retrieve one employee.
    response = client.get(f"/api/v1/employees/{employee_id}")

    assert response.status_code == 200
    assert response.json()["employee_number"] == "EMP-4001"

    # Deactivate the employee.
    client.patch(
        f"/api/v1/employees/{employee_id}",
        json={"is_active": False},
    )

    # Filter active employees.
    active_response = client.get(
        "/api/v1/employees/",
        params={"active_only": True},
    )

    assert active_response.status_code == 200
    assert all(
        employee_data["is_active"]
        for employee_data in active_response.json()
    )
