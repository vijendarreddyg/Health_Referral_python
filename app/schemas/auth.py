from pydantic import BaseModel, Field

from app.models.enums import Role


class RequestOtpIn(BaseModel):
    mobile: str = Field(min_length=10, max_length=13, pattern=r"^[+]?[0-9\s-]+$")


class VerifyOtpIn(BaseModel):
    mobile: str = Field(min_length=10, max_length=13, pattern=r"^[+]?[0-9\s-]+$")
    otp: str = Field(min_length=6, max_length=6, pattern=r"^\d{6}$")


class AuthUserOut(BaseModel):
    id: str
    name: str
    role: Role
    facilityId: str | None = None
    district: str | None = None
    facilityName: str | None = None


class VerifyOtpOut(BaseModel):
    token: str
    user: AuthUserOut

