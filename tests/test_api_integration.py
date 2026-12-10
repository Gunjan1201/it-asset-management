from collections.abc import Generator
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from it_asset_management.database.connection import Base
from it_asset_management.database.dependencies import get_db
from it_asset_management.main import app
from it_asset_management.models.roles import UserRole
from it_asset_management.models.user import User
from it_asset_management.security import create_access_token


@pytest.fixture
def api_clients(
    tmp_path,
) -> Generator[dict[str, TestClient], None, None]:
    """Provide admin and technician clients using an isolated test database."""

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

    admin_client = TestClient(app)
    technician_client = TestClient(app)

    # Register the administrator account.
    admin_registration = admin_client.post(
        "/api/v1/users/register",
        json={
            "email": "admin@example.com",
            "full_name": "Test Administrator",
            "password": "AdminPassword123!",
        },
    )

    assert admin_registration.status_code == 201

    # Register the technician account.
    technician_registration = technician_client.post(
        "/api/v1/users/register",
        json={
            "email": "technician@example.com",
            "full_name": "Test Technician",
            "password": "TechnicianPassword123!",
        },
    )

    assert technician_registration.status_code == 201

    # Promote the test administrator directly in the test database.
    # Public registration must never allow users to choose their own role.
    with TestSessionLocal() as db:
        admin_user = db.scalar(
            select(User).where(User.email == "admin@example.com")
        )

        assert admin_user is not None

        admin_user.role = UserRole.ADMIN
        db.commit()

    # Log in as administrator.
    admin_login = admin_client.post(
        "/api/v1/users/login",
        data={
            "username": "admin@example.com",
            "password": "AdminPassword123!",
        },
    )

    assert admin_login.status_code == 200

    admin_token = admin_login.json()["access_token"]

    admin_client.headers.update(
        {"Authorization": f"Bearer {admin_token}"}
    )

    # Log in as IT technician.
    technician_login = technician_client.post(
        "/api/v1/users/login",
        data={
            "username": "technician@example.com",
            "password": "TechnicianPassword123!",
        },
    )

    assert technician_login.status_code == 200

    technician_token = technician_login.json()["access_token"]

    technician_client.headers.update(
        {"Authorization": f"Bearer {technician_token}"}
    )

    yield {
        "admin": admin_client,
        "technician": technician_client,
    }

    admin_client.close()
    technician_client.close()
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


def test_complete_asset_assignment_lifecycle(
    api_clients: dict[str, TestClient],
):
    """Test employee creation, assignment, return, and reassignment."""

    client = api_clients["admin"]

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


def test_inactive_employee_cannot_receive_asset(
    api_clients: dict[str, TestClient],
):
    """Verify that deactivated employees cannot receive new assets."""

    client = api_clients["admin"]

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
    assignment_response.json()["error"]["message"]
    == "Cannot assign an asset to an inactive employee."
    )


def test_duplicate_employee_is_rejected(
    api_clients: dict[str, TestClient],
):
    """Verify that duplicate employee records are rejected."""

    client = api_clients["admin"]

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


def test_employee_can_be_retrieved_and_filtered(
    api_clients: dict[str, TestClient],
):
    """Verify employee retrieval and active employee filtering."""

    client = api_clients["admin"]

    employee_id = create_employee(client)

    # Retrieve one employee.
    response = client.get(f"/api/v1/employees/{employee_id}")

    assert response.status_code == 200
    assert response.json()["employee_number"] == "EMP-4001"

    # Deactivate the employee.
    update_response = client.patch(
        f"/api/v1/employees/{employee_id}",
        json={"is_active": False},
    )

    assert update_response.status_code == 200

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


def test_technician_cannot_create_employee(
    api_clients: dict[str, TestClient],
):
    """Verify that IT technicians cannot create employees."""

    client = api_clients["technician"]

    response = client.post(
        "/api/v1/employees/",
        json={
            "employee_number": "EMP-5001",
            "first_name": "Jane",
            "last_name": "Doe",
            "email": "jane.doe@company.com",
            "department": "IT",
        },
    )

    assert response.status_code == 403


def test_technician_cannot_update_employee(
    api_clients: dict[str, TestClient],
):
    """Verify that IT technicians cannot update employees."""

    admin_client = api_clients["admin"]
    technician_client = api_clients["technician"]

    employee_id = create_employee(admin_client)

    response = technician_client.patch(
        f"/api/v1/employees/{employee_id}",
        json={"is_active": False},
    )

    assert response.status_code == 403


def test_technician_can_view_employees(
    api_clients: dict[str, TestClient],
):
    """Verify that IT technicians can view employee records."""

    admin_client = api_clients["admin"]
    technician_client = api_clients["technician"]

    employee_id = create_employee(admin_client)

    response = technician_client.get(
        f"/api/v1/employees/{employee_id}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == employee_id


def test_technician_cannot_delete_asset(
    api_clients: dict[str, TestClient],
):
    """Verify that IT technicians cannot delete assets."""

    admin_client = api_clients["admin"]
    technician_client = api_clients["technician"]

    asset_id = create_asset(admin_client)

    response = technician_client.delete(
        f"/api/v1/assets/{asset_id}"
    )

    assert response.status_code == 403


def test_admin_can_delete_asset(
    api_clients: dict[str, TestClient],
):
    """Verify that administrators can delete assets."""

    client = api_clients["admin"]

    asset_id = create_asset(client)

    response = client.delete(
        f"/api/v1/assets/{asset_id}"
    )

    assert response.status_code == 204

    deleted_asset_response = client.get(
        f"/api/v1/assets/{asset_id}"
    )

    assert deleted_asset_response.status_code == 404


def test_protected_endpoint_rejects_unauthenticated_request(
    api_clients: dict[str, TestClient],
):
    """Verify that requests without authentication are rejected."""

    with TestClient(app) as client:
        response = client.get("/api/v1/assets/")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_protected_endpoint_rejects_invalid_token(
    api_clients: dict[str, TestClient],
):
    """Verify that an invalid JWT cannot access protected endpoints."""

    with TestClient(app) as client:
        client.headers.update(
            {"Authorization": "Bearer invalid.token.value"}
        )

        response = client.get("/api/v1/assets/")

    assert response.status_code == 401


def test_protected_endpoint_rejects_expired_token(
    api_clients: dict[str, TestClient],
):
    """Verify that expired JWTs cannot access protected endpoints."""

    expired_token = create_access_token(
        subject="1",
        expires_delta=timedelta(seconds=-1),
    )

    with TestClient(app) as client:
        client.headers.update(
            {"Authorization": f"Bearer {expired_token}"}
        )

        response = client.get("/api/v1/assets/")

    assert response.status_code == 401


def test_inactive_user_cannot_login_or_use_existing_token(
    api_clients: dict[str, TestClient],
    tmp_path,
):
    """Verify that inactive users cannot authenticate or access the API."""

    technician_client = api_clients["technician"]

    # Connect to the same isolated database used by the API fixture.
    test_engine = create_engine(
        f"sqlite:///{tmp_path / 'test_api.db'}",
        connect_args={"check_same_thread": False},
    )

    try:
        # Deactivate the technician directly in the test database.
        with Session(test_engine) as db:
            technician = db.scalar(
                select(User).where(
                    User.email == "technician@example.com"
                )
            )

            assert technician is not None

            technician.is_active = False
            db.commit()

        # An existing token must no longer work.
        existing_token_response = technician_client.get(
            "/api/v1/assets/"
        )

        assert existing_token_response.status_code == 401

        # An inactive user must not be able to log in again.
        with TestClient(app) as login_client:
            login_response = login_client.post(
                "/api/v1/users/login",
                data={
                    "username": "technician@example.com",
                    "password": "TechnicianPassword123!",
                },
            )

        assert login_response.status_code == 403

    finally:
        test_engine.dispose()


def test_public_registration_cannot_create_admin(
    api_clients: dict[str, TestClient],
):
    """Verify that public registration cannot assign the admin role."""

    client = api_clients["technician"]

    response = client.post(
        "/api/v1/users/register",
        json={
            "email": "unauthorized-admin@example.com",
            "full_name": "Unauthorized Administrator",
            "password": "SecurePassword123!",
            "role": "admin",
        },
    )

    assert response.status_code == 201
    assert response.json()["role"] == "it_technician"


def test_employees_can_be_filtered_by_department(
    api_clients: dict[str, TestClient],
):
    """Verify that employees can be filtered by department."""

    client = api_clients["admin"]

    create_employee(client)

    response = client.get(
        "/api/v1/employees/",
        params={"department": "it"},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["department"] == "IT"


def test_employees_can_be_searched(
    api_clients: dict[str, TestClient],
):
    """Verify that employee search matches names and other fields."""

    client = api_clients["admin"]

    employee_id = create_employee(client)

    response = client.get(
        "/api/v1/employees/",
        params={"search": "john"},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == employee_id


def test_employee_filters_can_be_combined(
    api_clients: dict[str, TestClient],
):
    """Verify that department, active status, and search work together."""

    client = api_clients["admin"]

    employee_id = create_employee(client)

    response = client.get(
        "/api/v1/employees/",
        params={
            "department": "IT",
            "active_only": True,
            "search": "john",
            "skip": 0,
            "limit": 10,
        },
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == employee_id



def test_assignments_can_be_filtered_by_employee(api_clients):
    client = api_clients["admin"]

    employee_id = create_employee(client)
    asset_id = create_asset(client)

    response = client.post(
        "/api/v1/assignments/",
        json={
            "employee_id": employee_id,
            "asset_id": asset_id,
        },
    )
    assert response.status_code == 201

    response = client.get(
        "/api/v1/assignments/",
        params={"employee_id": employee_id},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["employee_id"] == employee_id


def test_assignments_can_be_filtered_by_asset(api_clients):
    client = api_clients["admin"]

    employee_id = create_employee(client)
    asset_id = create_asset(client)

    response = client.post(
        "/api/v1/assignments/",
        json={
            "employee_id": employee_id,
            "asset_id": asset_id,
        },
    )
    assert response.status_code == 201

    response = client.get(
        "/api/v1/assignments/",
        params={"asset_id": asset_id},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["asset_id"] == asset_id


def test_assignments_can_be_filtered_by_returned_status(api_clients):
    client = api_clients["admin"]

    employee_id = create_employee(client)
    asset_id = create_asset(client)

    assignment_response = client.post(
        "/api/v1/assignments/",
        json={
            "employee_id": employee_id,
            "asset_id": asset_id,
        },
    )
    assert assignment_response.status_code == 201

    assignment_id = assignment_response.json()["id"]

    return_response = client.post(
        f"/api/v1/assignments/{assignment_id}/return"
    )
    assert return_response.status_code == 200

    active_response = client.get(
        "/api/v1/assignments/",
        params={"active_only": True},
    )

    returned_response = client.get(
        "/api/v1/assignments/",
        params={"returned_only": True},
    )

    assert active_response.status_code == 200
    assert returned_response.status_code == 200

    assert all(
        item["id"] != assignment_id
        for item in active_response.json()
    )

    assert any(
        item["id"] == assignment_id
        for item in returned_response.json()
    )


def test_assignment_filters_can_be_combined(api_clients):
    client = api_clients["admin"]

    employee_id = create_employee(client)
    asset_id = create_asset(client)

    assignment_response = client.post(
        "/api/v1/assignments/",
        json={
            "employee_id": employee_id,
            "asset_id": asset_id,
        },
    )
    assert assignment_response.status_code == 201

    response = client.get(
        "/api/v1/assignments/",
        params={
            "employee_id": employee_id,
            "asset_id": asset_id,
            "active_only": True,
            "skip": 0,
            "limit": 10,
        },
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["employee_id"] == employee_id
    assert response.json()[0]["asset_id"] == asset_id
