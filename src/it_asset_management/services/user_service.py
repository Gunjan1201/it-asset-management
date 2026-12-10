
from sqlalchemy import select
from sqlalchemy.orm import Session

from it_asset_management.models.user import User
from it_asset_management.schemas.user import UserCreate
from it_asset_management.security import hash_password, verify_password


class UserAlreadyExistsError(Exception):
    """Raised when a user with the same email already exists."""


def create_user(db: Session, user_data: UserCreate) -> User:
    """Create a new user with a securely hashed password."""

    existing_user = db.scalar(
        select(User).where(User.email == str(user_data.email))
    )

    if existing_user:
        raise UserAlreadyExistsError(
            "A user with this email already exists."
        )

    new_user = User(
        email=str(user_data.email),
        full_name=user_data.full_name,
        hashed_password=hash_password(user_data.password),
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except Exception:
        db.rollback()
        raise

    return new_user


class InvalidCredentialsError(Exception):
    """Raised when login credentials are invalid."""


class InactiveUserError(Exception):
    """Raised when an inactive user attempts to log in."""


def authenticate_user(
    db: Session,
    email: str,
    password: str,
) -> User:
    """Authenticate a user using email and password."""

    user = db.scalar(
        select(User).where(User.email == email)
    )

    if user is None:
        raise InvalidCredentialsError("Invalid email or password.")

    if not verify_password(password, user.hashed_password):
        raise InvalidCredentialsError("Invalid email or password.")

    if not user.is_active:
        raise InactiveUserError("This account is inactive.")

    return user

