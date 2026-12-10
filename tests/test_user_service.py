
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from it_asset_management.database.connection import Base
from it_asset_management.models.roles import UserRole
from it_asset_management.models.user import User
from it_asset_management.schemas.user import UserCreate
from it_asset_management.services.user_service import (
    InactiveUserError,
    InvalidCredentialsError,
    UserAlreadyExistsError,
    authenticate_user,
    create_user,
)


@pytest.fixture
def db_session():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=test_engine)

    testing_session = sessionmaker(
        bind=test_engine,
        autoflush=False,
        expire_on_commit=False,
    )

    session = testing_session()

    try:
        yield session
    finally:
        session.close()
        test_engine.dispose()


def test_create_user_successfully(db_session):
    user_data = UserCreate(
        email="technician@example.com",
        full_name="John Smith",
        password="StrongPassword123!",
    )

    user = create_user(db_session, user_data)

    assert user.id is not None
    assert user.email == "technician@example.com"
    assert user.full_name == "John Smith"
    assert user.hashed_password != "StrongPassword123!"
    assert user.hashed_password.startswith("$argon2")
    assert user.role == UserRole.IT_TECHNICIAN
    assert user.is_active is True


def test_create_user_rejects_duplicate_email(db_session):
    user_data = UserCreate(
        email="technician@example.com",
        full_name="John Smith",
        password="StrongPassword123!",
    )

    create_user(db_session, user_data)

    with pytest.raises(UserAlreadyExistsError):
        create_user(db_session, user_data)


def test_created_user_is_saved_in_database(db_session):
    user_data = UserCreate(
        email="admin@example.com",
        full_name="Jane Smith",
        password="AnotherStrongPassword123!",
    )

    created_user = create_user(db_session, user_data)

    saved_user = db_session.get(User, created_user.id)

    assert saved_user is not None
    assert saved_user.email == "admin@example.com"


def test_authenticate_user_successfully(db_session):
    user_data = UserCreate(
        email="technician@example.com",
        full_name="John Smith",
        password="StrongPassword123!",
    )

    create_user(db_session, user_data)

    authenticated_user = authenticate_user(
        db_session,
        email="technician@example.com",
        password="StrongPassword123!",
    )

    assert authenticated_user.email == "technician@example.com"


def test_authenticate_user_rejects_wrong_password(db_session):
    user_data = UserCreate(
        email="technician@example.com",
        full_name="John Smith",
        password="StrongPassword123!",
    )

    create_user(db_session, user_data)

    with pytest.raises(InvalidCredentialsError):
        authenticate_user(
            db_session,
            email="technician@example.com",
            password="WrongPassword123!",
        )


def test_authenticate_user_rejects_unknown_email(db_session):
    with pytest.raises(InvalidCredentialsError):
        authenticate_user(
            db_session,
            email="unknown@example.com",
            password="StrongPassword123!",
        )


def test_authenticate_user_rejects_inactive_user(db_session):
    user_data = UserCreate(
        email="technician@example.com",
        full_name="John Smith",
        password="StrongPassword123!",
    )

    user = create_user(db_session, user_data)
    user.is_active = False
    db_session.commit()

    with pytest.raises(InactiveUserError):
        authenticate_user(
            db_session,
            email="technician@example.com",
            password="StrongPassword123!",
        )

