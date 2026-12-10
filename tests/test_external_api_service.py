import httpx
import pytest

from it_asset_management.schemas.external_user import ExternalUserResponse
from it_asset_management.services.external_api_service import (
    ExternalAPIError,
    get_external_user,
)


@pytest.mark.asyncio
async def test_get_external_user_success() -> None:
    """Return a validated user when the external API succeeds."""

    def mock_handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/users/1"

        return httpx.Response(
            status_code=200,
            json={
                "id": 1,
                "name": "Leanne Graham",
                "username": "Bret",
                "email": "Sincere@april.biz",
                "phone": "1-770-736-8031",
                "website": "hildegard.org",
            },
        )

    transport = httpx.MockTransport(mock_handler)

    user = await get_external_user(
        user_id=1,
        transport=transport,
    )

    assert isinstance(user, ExternalUserResponse)
    assert user.id == 1
    assert user.name == "Leanne Graham"
    assert user.username == "Bret"
    assert user.email == "Sincere@april.biz"


@pytest.mark.asyncio
async def test_get_external_user_http_error() -> None:
    """Raise ExternalAPIError when the external API returns 404."""

    def mock_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            status_code=404,
            json={"detail": "Not Found"},
        )

    transport = httpx.MockTransport(mock_handler)

    with pytest.raises(
        ExternalAPIError,
        match="External API returned an unsuccessful response.",
    ):
        await get_external_user(
            user_id=999,
            transport=transport,
        )


@pytest.mark.asyncio
async def test_get_external_user_timeout() -> None:
    """Raise ExternalAPIError when the external API times out."""

    def mock_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout(
            "External API request timed out.",
            request=request,
        )

    transport = httpx.MockTransport(mock_handler)

    with pytest.raises(
        ExternalAPIError,
        match="External API request timed out.",
    ):
        await get_external_user(
            user_id=1,
            transport=transport,
        )


@pytest.mark.asyncio
async def test_get_external_user_connection_error() -> None:
    """Raise ExternalAPIError when a connection cannot be established."""

    def mock_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError(
            "Unable to connect to external API.",
            request=request,
        )

    transport = httpx.MockTransport(mock_handler)

    with pytest.raises(
        ExternalAPIError,
        match="Unable to connect to external API.",
    ):
        await get_external_user(
            user_id=1,
            transport=transport,
        )


@pytest.mark.asyncio
async def test_get_external_user_invalid_json() -> None:
    """Raise ExternalAPIError when the external API returns invalid JSON."""

    def mock_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            status_code=200,
            content=b"this is not valid JSON",
        )

    transport = httpx.MockTransport(mock_handler)

    with pytest.raises(
        ExternalAPIError,
        match="External API returned invalid JSON or data.",
    ):
        await get_external_user(
            user_id=1,
            transport=transport,
        )


@pytest.mark.asyncio
async def test_get_external_user_invalid_data() -> None:
    """Raise ExternalAPIError when response data fails schema validation."""

    def mock_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            status_code=200,
            json={
                "id": 1,
                "name": "Leanne Graham",
                "username": "Bret",
                "email": "not-a-valid-email",
            },
        )

    transport = httpx.MockTransport(mock_handler)

    with pytest.raises(
        ExternalAPIError,
        match="External API returned invalid JSON or data.",
    ):
        await get_external_user(
            user_id=1,
            transport=transport,
        )
