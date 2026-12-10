from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status

from it_asset_management.database.permissions import require_it_access
from it_asset_management.models.user import User
from it_asset_management.schemas.external_user import ExternalUserResponse
from it_asset_management.services.external_api_service import (
    ExternalAPIError,
    get_external_user,
)

router = APIRouter(
    prefix="/api/v1/external",
    tags=["External API"],
)


@router.get(
    "/users/{user_id}",
    response_model=ExternalUserResponse,
)
async def retrieve_external_user(
    user_id: Annotated[int, Path(gt=0)],
    current_user: Annotated[User, Depends(require_it_access)],
) -> ExternalUserResponse:
    """Retrieve a user from the external JSONPlaceholder API."""

    try:
        return await get_external_user(user_id)

    except ExternalAPIError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc
