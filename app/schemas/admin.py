from pydantic import BaseModel, Field

from app.models.enums import Role


class CreateUserIn(BaseModel):
    mobile: str = Field(pattern=r"^[6-9]\d{9}$")
    name: str = Field(min_length=2, max_length=100)
    nameTe: str | None = Field(default=None, max_length=100)
    role: Role
    facilityId: str | None = None
    district: str | None = Field(default=None, max_length=100)
    designation: str | None = Field(default=None, max_length=100)


class UpdateUserIn(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    nameTe: str | None = Field(default=None, max_length=100)
    role: Role | None = None
    facilityId: str | None = None
    district: str | None = Field(default=None, max_length=100)
    designation: str | None = Field(default=None, max_length=100)
    isActive: bool | None = None

