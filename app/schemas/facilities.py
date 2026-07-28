from datetime import datetime

from pydantic import BaseModel, Field

from app.models.enums import FacilityTier, ReferralUrgency
from app.schemas.common import ORMModel


class FacilitySearchQuery(BaseModel):
    conditionId: str
    mandalCode: str = Field(min_length=1)
    urgency: ReferralUrgency = ReferralUrgency.ROUTINE


class AvailabilityUpdateIn(BaseModel):
    availableBeds: int = Field(ge=0, le=9999)
    icuBeds: int | None = Field(default=None, ge=0, le=999)
    ventilators: int | None = Field(default=None, ge=0, le=99)
    operationTheatres: int | None = Field(default=None, ge=0, le=99)
    bloodBankAvailable: bool | None = None
    oxygenAvailable: bool | None = None
    notes: str | None = Field(default=None, max_length=500)


class FacilityResult(BaseModel):
    id: str
    name: str
    nameTe: str | None = None
    tier: FacilityTier
    facilityCode: str
    address: str
    district: str
    phone: str | None = None
    availableBeds: int
    icuBeds: int | None = None
    ventilators: int | None = None
    bloodBankAvailable: bool
    oxygenAvailable: bool
    distanceKm: float
    specialties: list[str]
    emergencyAvailable: bool


class AvailabilityOut(ORMModel):
    id: str
    facilityId: str
    availableBeds: int
    icuBeds: int | None = None
    ventilators: int | None = None
    operationTheatres: int | None = None
    bloodBankAvailable: bool
    oxygenAvailable: bool
    notes: str | None = None
    updatedAt: datetime


class FacilityOut(ORMModel):
    id: str
    facilityCode: str
    name: str
    nameTe: str | None = None
    tier: FacilityTier
    district: str
    mandal: str
    address: str
    phone: str | None = None
    emergencyAvailable: bool
    totalBeds: int
    isActive: bool


class FacilityEnvelope(BaseModel):
    data: FacilityOut


class FacilitySearchEnvelope(BaseModel):
    data: list[FacilityResult]


class AvailabilityEnvelope(BaseModel):
    data: AvailabilityOut

