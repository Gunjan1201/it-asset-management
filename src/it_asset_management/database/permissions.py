
from typing import Annotated

from fastapi import Depends, HTTPException, status

from it_asset_management.database.auth import get_current_user
from it_asset_management.models.roles import UserRole
from it_asset_management.models.user import User


def require_roles(*allowed_roles: UserRole):
    """Create a dependency that restricts access to specific user roles."""

    def role_checker(
        current_user: Annotated[User, Depends(get_current_user)],
    ) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action.",
            )

        return current_user

    return role_checker


require_admin = require_roles(UserRole.ADMIN)

require_it_access = require_roles(
    UserRole.ADMIN,
    UserRole.IT_TECHNICIAN,
)
