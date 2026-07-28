from datetime import datetime

from pydantic import BaseModel, Field, model_validator

from app.models.enums import Sex
from app.schemas.common import ORMModel


class PatientCreateIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    nameTe: str | None = Field(default=None, max_length=100)
    sex: Sex
    age: int = Field(ge=0, le=150)
    mobile: str | None = Field(default=None, pattern=r"^\d{10}$")
    aadhaarLast4: str | None = Field(default=None, pattern=r"^\d{4}$")
    address: str = Field(min_length=5, max_length=500)
    mandalCode: str = Field(min_length=1)
    district: str = Field(min_length=1, max_length=100)
    village: str | None = Field(default=None, max_length=100)


class PatientSearchQuery(BaseModel):
    mobile: str | None = Field(default=None, pattern=r"^\d{10}$")
    name: str | None = Field(default=None, min_length=2)
    aadhaarLast4: str | None = Field(default=None, pattern=r"^\d{4}$")

    @model_validator(mode="after")
    def validate_search(self) -> "PatientSearchQuery":
        if not self.mobile and not (self.name and self.aadhaarLast4):
            raise ValueError("Provide mobile OR (name + aadhaarLast4)")
        return self


class PatientOut(ORMModel):
    id: str
    name: str
    nameTe: str | None = None
    sex: Sex
    age: int | None = None
    mobileLastFour: str | None = None
    aadhaarLast4: str | None = None
    address: str | None = None
    mandalCode: str | None = None
    district: str
    village: str | None = None
    createdAt: datetime


class PatientEnvelope(BaseModel):
    data: PatientOut


class PatientListEnvelope(BaseModel):
    data: list[PatientOut]

