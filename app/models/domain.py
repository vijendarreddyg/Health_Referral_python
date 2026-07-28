import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.db.base import Base
from app.models.enums import (
    AmbulanceStatus,
    FacilityTier,
    ImportStatus,
    NotificationType,
    OutcomeType,
    ReferralStatus,
    ReferralUrgency,
    Role,
    Sex,
    SmsStatus,
    SmsType,
)


def uuid_str() -> str:
    return str(uuid.uuid4())


class TimestampMixin:
    createdAt: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updatedAt: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class User(Base, TimestampMixin):
    __tablename__ = "User"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    name: Mapped[str] = mapped_column(String(200))
    nameTe: Mapped[str | None] = mapped_column(String(200))
    mobileHash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    mobileLastFour: Mapped[str] = mapped_column(String(4))
    role: Mapped[Role] = mapped_column(SAEnum(Role, name="Role"))
    facilityId: Mapped[str | None] = mapped_column(String(36), ForeignKey("Facility.id"))
    district: Mapped[str | None] = mapped_column(String(100))
    designation: Mapped[str | None] = mapped_column(String(100))
    isActive: Mapped[bool] = mapped_column(Boolean, default=True)
    createdById: Mapped[str | None] = mapped_column(String(36), ForeignKey("User.id"))

    facility: Mapped["Facility | None"] = relationship(back_populates="users", foreign_keys=[facilityId])

    __table_args__ = (
        Index("ix_User_facilityId", "facilityId"),
        Index("ix_User_role", "role"),
        Index("ix_User_district_role", "district", "role"),
    )


class Facility(Base, TimestampMixin):
    __tablename__ = "Facility"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    facilityCode: Mapped[str] = mapped_column(String(30), unique=True)
    name: Mapped[str] = mapped_column(String(300))
    nameTe: Mapped[str | None] = mapped_column(String(300))
    tier: Mapped[FacilityTier] = mapped_column(SAEnum(FacilityTier, name="FacilityTier"))
    district: Mapped[str] = mapped_column(String(100))
    mandal: Mapped[str] = mapped_column(String(100))
    address: Mapped[str] = mapped_column(Text)
    addressTe: Mapped[str | None] = mapped_column(Text)
    lat: Mapped[Decimal] = mapped_column(Numeric(10, 7))
    lng: Mapped[Decimal] = mapped_column(Numeric(10, 7))
    phone: Mapped[str | None] = mapped_column(String(15))
    emergencyPhone: Mapped[str | None] = mapped_column(String(15))
    totalBeds: Mapped[int] = mapped_column(Integer, default=0)
    emergencyAvailable: Mapped[bool] = mapped_column(Boolean, default=False)
    isActive: Mapped[bool] = mapped_column(Boolean, default=True)

    users: Mapped[list[User]] = relationship(back_populates="facility")
    specialties: Mapped[list["FacilitySpecialty"]] = relationship(back_populates="facility")
    availability: Mapped["FacilityAvailability | None"] = relationship(back_populates="facility")

    __table_args__ = (
        Index("ix_Facility_district", "district"),
        Index("ix_Facility_tier", "tier"),
        Index("ix_Facility_isActive", "isActive"),
        Index("ix_Facility_tier_district_active", "tier", "district", "isActive"),
    )


class Specialty(Base):
    __tablename__ = "Specialty"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    code: Mapped[str | None] = mapped_column(String(30), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    nameTe: Mapped[str | None] = mapped_column(String(100))
    isActive: Mapped[bool] = mapped_column(Boolean, default=True)


class FacilitySpecialty(Base):
    __tablename__ = "FacilitySpecialty"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    facilityId: Mapped[str] = mapped_column(String(36), ForeignKey("Facility.id"))
    specialtyId: Mapped[str] = mapped_column(String(36), ForeignKey("Specialty.id"))
    isAvailable: Mapped[bool] = mapped_column(Boolean, default=True)
    unavailableReason: Mapped[str | None] = mapped_column(String(500))
    expectedRestorationAt: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    updatedById: Mapped[str | None] = mapped_column(String(36))
    updatedAt: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    facility: Mapped[Facility] = relationship(back_populates="specialties")
    specialty: Mapped[Specialty] = relationship()

    __table_args__ = (
        UniqueConstraint("facilityId", "specialtyId"),
        Index("ix_FacilitySpecialty_facilityId", "facilityId"),
        Index("ix_FacilitySpecialty_specialty_available", "specialtyId", "isAvailable"),
    )


class FacilityAvailability(Base):
    __tablename__ = "FacilityAvailability"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    facilityId: Mapped[str] = mapped_column(String(36), ForeignKey("Facility.id"), unique=True)
    availableBeds: Mapped[int] = mapped_column(Integer, default=0)
    icuBeds: Mapped[int | None] = mapped_column(Integer)
    ventilators: Mapped[int | None] = mapped_column(Integer)
    operationTheatres: Mapped[int | None] = mapped_column(Integer)
    bloodBankAvailable: Mapped[bool] = mapped_column(Boolean, default=False)
    oxygenAvailable: Mapped[bool] = mapped_column(Boolean, default=True)
    notes: Mapped[str | None] = mapped_column(String(500))
    updatedById: Mapped[str] = mapped_column(String(36), ForeignKey("User.id"))
    updatedAt: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), index=True
    )

    facility: Mapped[Facility] = relationship(back_populates="availability")


class ConditionSpecialtyMap(Base, TimestampMixin):
    __tablename__ = "ConditionSpecialtyMap"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    conditionLabel: Mapped[str] = mapped_column(String(200), index=True)
    conditionLabelTe: Mapped[str | None] = mapped_column(String(200))
    icd10Range: Mapped[str | None] = mapped_column(String(100))
    specialtyId: Mapped[str] = mapped_column(String(36), ForeignKey("Specialty.id"))
    priority: Mapped[int] = mapped_column(Integer, default=1)
    isActive: Mapped[bool] = mapped_column(Boolean, default=True, index=True)

    specialty: Mapped[Specialty] = relationship()


class MandalGps(Base):
    __tablename__ = "MandalGps"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    mandalCode: Mapped[str] = mapped_column(String(20), unique=True)
    mandalName: Mapped[str] = mapped_column(String(100))
    district: Mapped[str] = mapped_column(String(100), index=True)
    lat: Mapped[Decimal] = mapped_column(Numeric(10, 7))
    lng: Mapped[Decimal] = mapped_column(Numeric(10, 7))


class Patient(Base, TimestampMixin):
    __tablename__ = "Patient"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    name: Mapped[str] = mapped_column(String(200))
    nameTe: Mapped[str | None] = mapped_column(String(200))
    sex: Mapped[Sex] = mapped_column(SAEnum(Sex, name="Sex"))
    age: Mapped[int | None] = mapped_column(Integer)
    dateOfBirth: Mapped[date | None] = mapped_column(Date)
    mobileHash: Mapped[str | None] = mapped_column(String(64), index=True)
    mobileLastFour: Mapped[str | None] = mapped_column(String(4))
    aadhaarLast4: Mapped[str | None] = mapped_column(String(4), index=True)
    abhaId: Mapped[str | None] = mapped_column(String(30))
    address: Mapped[str | None] = mapped_column(Text)
    village: Mapped[str | None] = mapped_column(String(100))
    mandalCode: Mapped[str | None] = mapped_column(String(20))
    district: Mapped[str] = mapped_column(String(100), index=True)
    createdById: Mapped[str | None] = mapped_column(String(36), ForeignKey("User.id"))


class Referral(Base, TimestampMixin):
    __tablename__ = "Referral"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    referralCode: Mapped[str] = mapped_column(String(40), unique=True)
    clientGeneratedId: Mapped[str | None] = mapped_column(String(36), unique=True)
    patientId: Mapped[str] = mapped_column(String(36), ForeignKey("Patient.id"), index=True)
    fromFacilityId: Mapped[str] = mapped_column(String(36), ForeignKey("Facility.id"), index=True)
    toFacilityId: Mapped[str] = mapped_column(String(36), ForeignKey("Facility.id"), index=True)
    createdById: Mapped[str] = mapped_column(String(36), ForeignKey("User.id"), index=True)
    chiefComplaint: Mapped[str] = mapped_column(Text)
    chiefComplaintTe: Mapped[str | None] = mapped_column(Text)
    clinicalFindings: Mapped[str | None] = mapped_column(Text)
    provisionalDiagnosis: Mapped[str | None] = mapped_column(String(200))
    conditionId: Mapped[str | None] = mapped_column(String(36))
    reasonForReferral: Mapped[str] = mapped_column(Text)
    urgency: Mapped[ReferralUrgency] = mapped_column(SAEnum(ReferralUrgency, name="ReferralUrgency"), index=True)
    status: Mapped[ReferralStatus] = mapped_column(
        SAEnum(ReferralStatus, name="ReferralStatus"), default=ReferralStatus.CREATED, index=True
    )
    escalationJobId: Mapped[str | None] = mapped_column(String(100))
    teleconsultSessionId: Mapped[str | None] = mapped_column(String(36), ForeignKey("TeleconsultSession.id"))
    pdfPath: Mapped[str | None] = mapped_column(String(500))

    patient: Mapped[Patient] = relationship()
    fromFacility: Mapped[Facility] = relationship(foreign_keys=[fromFacilityId])
    toFacility: Mapped[Facility] = relationship(foreign_keys=[toFacilityId])
    createdBy: Mapped[User] = relationship()
    statusLogs: Mapped[list["ReferralStatusLog"]] = relationship(back_populates="referral")
    outcome: Mapped["ReferralOutcome | None"] = relationship(back_populates="referral")

    __table_args__ = (Index("ix_Referral_to_status", "toFacilityId", "status"),)


class ReferralStatusLog(Base):
    __tablename__ = "ReferralStatusLog"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    referralId: Mapped[str] = mapped_column(String(36), ForeignKey("Referral.id"), index=True)
    status: Mapped[ReferralStatus] = mapped_column(SAEnum(ReferralStatus, name="ReferralStatus"))
    changedById: Mapped[str | None] = mapped_column(String(36))
    changedBySystem: Mapped[bool] = mapped_column(Boolean, default=False)
    reason: Mapped[str | None] = mapped_column(String(500))
    altFacilityId: Mapped[str | None] = mapped_column(String(36))
    changedAt: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)

    referral: Mapped[Referral] = relationship(back_populates="statusLogs")


class ReferralOutcome(Base):
    __tablename__ = "ReferralOutcome"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    referralId: Mapped[str] = mapped_column(String(36), ForeignKey("Referral.id"), unique=True)
    confirmedDiagnosis: Mapped[str | None] = mapped_column(String(500))
    treatmentSummary: Mapped[str | None] = mapped_column(Text)
    outcomeType: Mapped[OutcomeType] = mapped_column(SAEnum(OutcomeType, name="OutcomeType"))
    recordedById: Mapped[str] = mapped_column(String(36), ForeignKey("User.id"))
    recordedAt: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    referral: Mapped[Referral] = relationship(back_populates="outcome")


class ReferralAttachment(Base):
    __tablename__ = "ReferralAttachment"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    referralId: Mapped[str] = mapped_column(String(36), ForeignKey("Referral.id"), index=True)
    fileName: Mapped[str] = mapped_column(String(255))
    s3Key: Mapped[str] = mapped_column(String(500))
    fileSizeKb: Mapped[int] = mapped_column(Integer)
    mimeType: Mapped[str] = mapped_column(String(100))
    uploadedAt: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class SmsLog(Base):
    __tablename__ = "SmsLog"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    smsType: Mapped[SmsType] = mapped_column(SAEnum(SmsType, name="SmsType"))
    referralId: Mapped[str | None] = mapped_column(String(36), ForeignKey("Referral.id"), index=True)
    triggeredById: Mapped[str] = mapped_column(String(36), ForeignKey("User.id"))
    recipientMasked: Mapped[str] = mapped_column(String(15))
    templateId: Mapped[str | None] = mapped_column(String(50))
    messageText: Mapped[str] = mapped_column(Text)
    language: Mapped[str] = mapped_column(String(5), default="en")
    status: Mapped[SmsStatus] = mapped_column(SAEnum(SmsStatus, name="SmsStatus"), index=True)
    gatewayMessageId: Mapped[str | None] = mapped_column(String(100))
    failureReason: Mapped[str | None] = mapped_column(String(300))
    sentAt: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)


class AmbulanceRequest(Base):
    __tablename__ = "AmbulanceRequest"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    referralId: Mapped[str] = mapped_column(String(36), ForeignKey("Referral.id"), unique=True, index=True)
    requestedById: Mapped[str] = mapped_column(String(36), ForeignKey("User.id"))
    status: Mapped[AmbulanceStatus] = mapped_column(
        SAEnum(AmbulanceStatus, name="AmbulanceStatus"), default=AmbulanceStatus.REQUESTED
    )
    apiResponse: Mapped[dict | None] = mapped_column(JSONB)
    requestedAt: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    dispatchedAt: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    arrivedAt: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class TeleconsultSession(Base):
    __tablename__ = "TeleconsultSession"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    initiatedById: Mapped[str] = mapped_column(String(36), ForeignKey("User.id"), index=True)
    sessionUrl: Mapped[str | None] = mapped_column(String(500))
    outcome: Mapped[str | None] = mapped_column(String(50))
    outcomeNotes: Mapped[str | None] = mapped_column(Text)
    startedAt: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    endedAt: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Notification(Base):
    __tablename__ = "Notification"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    userId: Mapped[str] = mapped_column(String(36), ForeignKey("User.id"))
    referralId: Mapped[str | None] = mapped_column(String(36), ForeignKey("Referral.id"), index=True)
    notificationType: Mapped[NotificationType] = mapped_column(SAEnum(NotificationType, name="NotificationType"))
    message: Mapped[str] = mapped_column(String(500))
    isRead: Mapped[bool] = mapped_column(Boolean, default=False)
    createdAt: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (Index("ix_Notification_user_read_created", "userId", "isRead", "createdAt"),)


class ImportLog(Base):
    __tablename__ = "ImportLog"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    importType: Mapped[str] = mapped_column(String(50))
    fileName: Mapped[str] = mapped_column(String(255))
    s3Key: Mapped[str | None] = mapped_column(String(500))
    importedById: Mapped[str] = mapped_column(String(36), ForeignKey("User.id"))
    status: Mapped[ImportStatus] = mapped_column(SAEnum(ImportStatus, name="ImportStatus"), default=ImportStatus.PENDING)
    totalRows: Mapped[int] = mapped_column(Integer, default=0)
    importedRows: Mapped[int] = mapped_column(Integer, default=0)
    errorRows: Mapped[int] = mapped_column(Integer, default=0)
    errorSummary: Mapped[dict | list | None] = mapped_column(JSONB)
    importedAt: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)
    completedAt: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class AuditLog(Base):
    __tablename__ = "AuditLog"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    userId: Mapped[str | None] = mapped_column(String(36), ForeignKey("User.id"), index=True)
    action: Mapped[str] = mapped_column(String(100), index=True)
    entityType: Mapped[str | None] = mapped_column(String(50))
    entityId: Mapped[str | None] = mapped_column(String(36))
    metadata_: Mapped[dict | None] = mapped_column("metadata", JSONB)
    ipAddress: Mapped[str] = mapped_column(String(45))
    userAgent: Mapped[str | None] = mapped_column(String(500))
    createdAt: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)


class ReferralSequence(Base):
    __tablename__ = "ReferralSequence"

    facilityCode: Mapped[str] = mapped_column(String(30), primary_key=True)
    year: Mapped[int] = mapped_column(Integer, primary_key=True)
    lastSequence: Mapped[int] = mapped_column(Integer, default=0)
