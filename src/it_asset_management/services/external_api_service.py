import logging

import httpx

from it_asset_management.schemas.external_user import ExternalUserResponse

logger = logging.getLogger(__name__)

EXTERNAL_API_BASE_URL = "https://jsonplaceholder.typicode.com"


class ExternalAPIError(Exception):
    """Raised when the external API request fails."""


async def get_external_user(
    user_id: int,
    transport: httpx.AsyncBaseTransport | None = None,
) -> ExternalUserResponse:
    """Retrieve and validate a user from the external API."""

    url = f"{EXTERNAL_API_BASE_URL}/users/{user_id}"

    timeout = httpx.Timeout(
        timeout=10.0,
        connect=5.0,
    )

    try:
        async with httpx.AsyncClient(
            timeout=timeout,
            transport=transport,
        ) as client:
            response = await client.get(url)

            response.raise_for_status()

            user = ExternalUserResponse.model_validate(response.json())

            logger.info(
                "Successfully retrieved external user with ID %s",
                user_id,
            )

            return user

    except httpx.TimeoutException as exc:
        logger.warning(
            "External API request timed out for user ID %s",
            user_id,
        )
        raise ExternalAPIError("External API request timed out.") from exc

    except httpx.HTTPStatusError as exc:
        logger.warning(
            "External API returned HTTP %s for user ID %s",
            exc.response.status_code,
            user_id,
        )
        raise ExternalAPIError(
            "External API returned an unsuccessful response."
        ) from exc

    except httpx.RequestError as exc:
        logger.exception(
            "Unable to connect to external API for user ID %s",
            user_id,
        )
        raise ExternalAPIError("Unable to connect to external API.") from exc

    except ValueError as exc:
        logger.exception(
            "External API returned invalid JSON or data for user ID %s",
            user_id,
        )
        raise ExternalAPIError("External API returned invalid JSON or data.") from exc
