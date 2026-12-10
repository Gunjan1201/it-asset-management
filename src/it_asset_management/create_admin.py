
from getpass import getpass

from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from it_asset_management.database.connection import SessionLocal
from it_asset_management.models.roles import UserRole
from it_asset_management.models.user import User
from it_asset_management.schemas.user import UserCreate
from it_asset_management.security import hash_password


def create_first_admin() -> int:
    """Create the first administrator through a secure CLI process."""

    with SessionLocal() as db:
        existing_admin = db.scalar(
            select(User).where(User.role == UserRole.ADMIN)
        )

        if existing_admin:
            print("An administrator already exists. Bootstrap cancelled.")
            return 1

        print("Create the first administrator account.")
        print("The password will not be displayed while typing.\n")

        email = input("Email: ").strip()
        full_name = input("Full name: ").strip()
        password = getpass("Password: ")
        confirm_password = getpass("Confirm password: ")

        if password != confirm_password:
            print("Error: Passwords do not match.")
            return 1

        try:
            user_data = UserCreate(
                email=email,
                full_name=full_name,
                password=password,
            )
        except ValidationError as exc:
            print(f"Invalid administrator details:\n{exc}")
            return 1

        existing_user = db.scalar(
            select(User).where(User.email == str(user_data.email))
        )

        if existing_user:
            print("A user with this email already exists.")
            return 1

        admin = User(
            email=str(user_data.email),
            full_name=user_data.full_name,
            hashed_password=hash_password(user_data.password),
            role=UserRole.ADMIN,
        )

        try:
            db.add(admin)
            db.commit()
            db.refresh(admin)
        except IntegrityError:
            db.rollback()
            print("Could not create administrator: email may already exist.")
            return 1
        except SQLAlchemyError:
            db.rollback()
            print("Database error. Administrator was not created.")
            return 1

        print("\nAdministrator created successfully.")
        print(f"Account: {admin.email}")
        print(f"Role: {admin.role.value}")

        return 0


if __name__ == "__main__":
    raise SystemExit(create_first_admin())
