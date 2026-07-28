from datetime import datetime

from pydantic import BaseModel, Field

from app.models.enums import OutcomeType, ReferralStatus, ReferralUrgency, Sex
from app.schemas.common import ORMModel


class CreateReferralIn(BaseModel):
    patientId: str
    toFacilityId: str
    conditionId: str | None = None
    chiefComplaint: str = Field(min_length=5, max_length=1000)
    chiefComplaintTe: str | None = Field(default=None, max_length=1000)
    clinicalFindings: str | None = Field(default=None, max_length=2000)
    provisionalDiagnosis: str | None = Field(default=None, max_length=200)
    reasonForReferral: str = Field(min_length=5, max_length=1000)
    urgency: ReferralUrgency
    sendSms: bool = True
    patientMobile: str | None = Field(default=None, pattern=r"^[6-9]\d{9}$")
    clientGeneratedId: str | None = None


class UpdateStatusIn(BaseModel):
    status: ReferralStatus
    reason: str | None = Field(default=None, max_length=500)
    altFacilityId: str | None = None


class RecordOutcomeIn(BaseModel):
    outcomeType: OutcomeType
    confirmedDiagnosis: str | None = Field(default=None, max_length=500)
    treatmentSummary: str | None = Field(default=None, max_length=2000)


class ListReferralQuery(BaseModel):
    status: ReferralStatus | None = None
    urgency: ReferralUrgency | None = None
    facilityId: str | None = None
    page: int = Field(default=1, ge=1)
    pageSize: int = Field(default=20, ge=1, le=100)


class ReferralPatientOut(ORMModel):
    id: str
    name: str
    sex: Sex
    age: int | None = None


class ReferralFacilityOut(ORMModel):
    id: str
    name: str
    tier: str


class StatusLogOut(ORMModel):
    status: ReferralStatus
    changedAt: datetime
    reason: str | None = None


class OutcomeOut(ORMModel):
    outcomeType: OutcomeType
    confirmedDiagnosis: str | None = None
    treatmentSummary: str | None = None
    recordedAt: datetime


class ReferralSummaryOut(ORMModel):
    id: str
    referralCode: str
    urgency: ReferralUrgency
    status: ReferralStatus
    createdAt: datetime
    chiefComplaint: str
    patient: ReferralPatientOut
    fromFacility: ReferralFacilityOut
    toFacility: ReferralFacilityOut


class ReferralDetailOut(ReferralSummaryOut):
    chiefComplaintTe: str | None = None
    clinicalFindings: str | None = None
    provisionalDiagnosis: str | None = None
    reasonForReferral: str
    statusLogs: list[StatusLogOut] = Field(default_factory=list)
    outcome: OutcomeOut | None = None
    pdfPath: str | None = None


class ReferralEnvelope(BaseModel):
    data: ReferralDetailOut


class ReferralListEnvelope(BaseModel):
    items: list[ReferralSummaryOut]
    total: int
    page: int
    pageSize: int
    totalPages: int
