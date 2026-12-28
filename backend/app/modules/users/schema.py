from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, EmailStr, field_validator, Field, ConfigDict

class UserCreate(BaseModel):
    email: EmailStr = Field(..., max_length=320)
    full_name: str = Field(..., min_length=1, max_length=100)

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    @field_validator("email", mode="after")
    @classmethod
    def lowercase_email(cls, value: EmailStr) -> str:
        return value.strip().lower()


class UserResponse(BaseModel):
    id: UUID
    email: EmailStr
    full_name: str
    status: Literal["active", "disabled"]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)