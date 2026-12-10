
import pytest
from pydantic import ValidationError

from it_asset_management.models.roles import UserRole
from it_asset_management.schemas.user import UserCreate


def test_user_create_with_valid_data():
    user = UserCreate(
        email="technician@example.com",
        full_name="John Smith",
        password="StrongPassword123!",
    )

    assert user.email == "technician@example.com"
    assert user.full_name == "John Smith"
    assert user.password == "StrongPassword123!"


def test_user_create_rejects_invalid_email():
    with pytest.raises(ValidationError):
        UserCreate(
            email="invalid-email",
            full_name="John Smith",
            password="StrongPassword123!",
        )


def test_user_create_rejects_short_password():
    with pytest.raises(ValidationError):
        UserCreate(
            email="technician@example.com",
            full_name="John Smith",
            password="short",
        )


def test_user_create_does_not_accept_role():
    user = UserCreate(
        email="technician@example.com",
        full_name="John Smith",
        password="StrongPassword123!",
    )

    assert not hasattr(user, "role")


def test_default_user_role_is_it_technician():
    assert UserRole.IT_TECHNICIAN.value == "it_technician"
