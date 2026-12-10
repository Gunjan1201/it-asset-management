from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ExternalUserResponse(BaseModel):
    """Validated response from the external JSONPlaceholder API."""

    id: int = Field(gt=0)
    name: str = Field(min_length=1)
    username: str = Field(min_length=1)
    email: EmailStr
    phone: str | None = None
    website: str | None = None

    model_config = ConfigDict(
        extra="ignore",
    )
