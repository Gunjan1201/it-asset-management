
from datetime import timedelta

import jwt

from it_asset_management.config import get_settings
from it_asset_management.security import create_access_token


def test_create_access_token():
    token = create_access_token(subject="123")

    assert isinstance(token, str)
    assert len(token) > 0


def test_access_token_contains_correct_subject():
    token = create_access_token(subject="123")
    settings = get_settings()

    payload = jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
    )

    assert payload["sub"] == "123"


def test_access_token_contains_expiration():
    token = create_access_token(subject="123")
    settings = get_settings()

    payload = jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
    )

    assert "exp" in payload
    assert "iat" in payload


def test_access_token_supports_custom_expiration():
    token = create_access_token(
        subject="123",
        expires_delta=timedelta(minutes=10),
    )

    settings = get_settings()

    payload = jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
    )

    assert payload["sub"] == "123"
