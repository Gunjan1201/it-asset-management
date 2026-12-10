
from datetime import timedelta

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from it_asset_management.database.auth import get_current_user
from it_asset_management.database.connection import Base
from it_asset_management.models.user import User
from it_asset_management.schemas.user import UserCreate
from it_asset_management.security import (
    create_access_token,
    hash_password,
)
from it_asset_management.services.user_service import create_user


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


def test_get_current_user_successfully(db_session):
    user_data = UserCreate(
        email="technician@example.com",
        full_name="John Smith",
        password="StrongPassword123!",
    )

    user = create_user(db_session, user_data)
    token = create_access_token(subject=str(user.id))

    authenticated_user = get_current_user(token, db_session)

    assert authenticated_user.id == user.id
    assert authenticated_user.email == user.email


def test_get_current_user_rejects_invalid_token(db_session):
    with pytest.raises(HTTPException) as exc_info:
        get_current_user("invalid.token.value", db_session)

    assert exc_info.value.status_code == 401


def test_get_current_user_rejects_expired_token(db_session):
    token = create_access_token(
        subject="1",
        expires_delta=timedelta(seconds=-1),
    )

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(token, db_session)

    assert exc_info.value.status_code == 401


def test_get_current_user_rejects_unknown_user(db_session):
    token = create_access_token(subject="999")

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(token, db_session)

    assert exc_info.value.status_code == 401


def test_get_current_user_rejects_inactive_user(db_session):
    user = User(
        email="inactive@example.com",
        full_name="Inactive User",
        hashed_password=hash_password("StrongPassword123!"),
        is_active=False,
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    token = create_access_token(subject=str(user.id))

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(token, db_session)

    assert exc_info.value.status_code == 401
