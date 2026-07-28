from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.errors import forbidden, not_found, unprocessable
from app.models.domain import (
    Facility,
    Patient,
    Referral,
    ReferralOutcome,
    ReferralSequence,
    ReferralStatusLog,
    User,
)
from app.models.enums import ReferralStatus, Role
from app.schemas.referrals import (
    CreateReferralIn,
    ListReferralQuery,
    RecordOutcomeIn,
    UpdateStatusIn,
)

ALLOWED_TRANSITIONS: dict[ReferralStatus, list[ReferralStatus]] = {
    ReferralStatus.CREATED: [ReferralStatus.ACKNOWLEDGED],
    ReferralStatus.ACKNOWLEDGED: [
        ReferralStatus.ACCEPTED,
        ReferralStatus.DEFERRED,
        ReferralStatus.REDIRECTED,
    ],
    ReferralStatus.ACCEPTED: [ReferralStatus.PATIENT_ARRIVED],
    ReferralStatus.PATIENT_ARRIVED: [ReferralStatus.OUTCOME_RECORDED],
}

VALID_STATUS_ROLES: dict[ReferralStatus, list[Role]] = {
    ReferralStatus.ACKNOWLEDGED: [Role.SPECIALIST, Role.MEDICAL_SUPERINTENDENT, Role.COUNTER_STAFF],
    ReferralStatus.ACCEPTED: [Role.SPECIALIST, Role.MEDICAL_SUPERINTENDENT],
    ReferralStatus.DEFERRED: [Role.SPECIALIST, Role.MEDICAL_SUPERINTENDENT],
    ReferralStatus.REDIRECTED: [Role.SPECIALIST, Role.MEDICAL_SUPERINTENDENT],
    ReferralStatus.PATIENT_ARRIVED: [Role.COUNTER_STAFF, Role.SPECIALIST, Role.MEDICAL_SUPERINTENDENT],
}


async def generate_referral_code(facility_code: str, db: AsyncSession) -> str:
    year = datetime.now().year
    stmt = (
        insert(ReferralSequence)
        .values(facilityCode=facility_code, year=year, lastSequence=1)
        .on_conflict_do_update(
            index_elements=[ReferralSequence.facilityCode, ReferralSequence.year],
            set_={"lastSequence": ReferralSequence.lastSequence + 1},
        )
        .returning(ReferralSequence.lastSequence)
    )
    seq = (await db.execute(stmt)).scalar_one()
    return f"TS-{facility_code}-{year}-{str(seq).zfill(8)}"


def referral_detail_options():
    return (
        selectinload(Referral.patient),
        selectinload(Referral.fromFacility),
        selectinload(Referral.toFacility),
        selectinload(Referral.createdBy),
        selectinload(Referral.statusLogs),
        selectinload(Referral.outcome),
    )


async def get_referral(referral_id: str, user: User, db: AsyncSession) -> Referral:
    referral = (
        await db.execute(
            select(Referral).where(Referral.id == referral_id).options(*referral_detail_options())
        )
    ).scalar_one_or_none()
    if not referral:
        raise not_found("Referral not found", "REFERRAL_NOT_FOUND")
    if user.facilityId and referral.fromFacilityId != user.facilityId and referral.toFacilityId != user.facilityId:
        raise forbidden("Access denied")
    return referral


async def get_referral_by_code(code: str, db: AsyncSession) -> Referral:
    referral = (
        await db.execute(select(Referral).where(Referral.referralCode == code).options(*referral_detail_options()))
    ).scalar_one_or_none()
    if not referral:
        raise not_found("Referral not found", "REFERRAL_NOT_FOUND")
    return referral


async def create_referral(data: CreateReferralIn, creator: User, db: AsyncSession) -> Referral:
    if not creator.facilityId:
        raise forbidden("You must be assigned to a facility to create referrals", "NO_FACILITY_ASSIGNED")

    from_facility = await db.get(Facility, creator.facilityId)
    to_facility = await db.get(Facility, data.toFacilityId)
    patient = await db.get(Patient, data.patientId)
    if not from_facility:
        raise not_found("Referring facility not found", "FACILITY_NOT_FOUND")
    if not to_facility:
        raise not_found("Receiving facility not found", "FACILITY_NOT_FOUND")
    if not patient:
        raise not_found("Patient not found", "PATIENT_NOT_FOUND")

    if data.clientGeneratedId:
        existing = (
            await db.execute(select(Referral).where(Referral.clientGeneratedId == data.clientGeneratedId).options(*referral_detail_options()))
        ).scalar_one_or_none()
        if existing:
            return existing

    code = await generate_referral_code(from_facility.facilityCode, db)
    referral = Referral(
        referralCode=code,
        clientGeneratedId=data.clientGeneratedId,
        patientId=data.patientId,
        fromFacilityId=creator.facilityId,
        toFacilityId=data.toFacilityId,
        createdById=creator.id,
        chiefComplaint=data.chiefComplaint,
        chiefComplaintTe=data.chiefComplaintTe,
        clinicalFindings=data.clinicalFindings,
        provisionalDiagnosis=data.provisionalDiagnosis,
        conditionId=data.conditionId,
        reasonForReferral=data.reasonForReferral,
        urgency=data.urgency,
        status=ReferralStatus.CREATED,
    )
    db.add(referral)
    await db.flush()
    db.add(ReferralStatusLog(referralId=referral.id, status=ReferralStatus.CREATED, changedById=creator.id))
    await db.commit()
    return await get_referral(referral.id, creator, db)


async def list_referrals(query: ListReferralQuery, user: User, db: AsyncSession) -> dict:
    stmt = select(Referral).options(selectinload(Referral.patient), selectinload(Referral.fromFacility), selectinload(Referral.toFacility))
    count_stmt = select(func.count(Referral.id))
    filters = []
    if query.status:
        filters.append(Referral.status == query.status)
    if query.urgency:
        filters.append(Referral.urgency == query.urgency)

    if user.role in {Role.SPECIALIST, Role.MEDICAL_SUPERINTENDENT, Role.COUNTER_STAFF} and user.facilityId:
        filters.append(Referral.toFacilityId == user.facilityId)
    elif user.role in {Role.MEDICAL_OFFICER, Role.ANM_ASHA} and user.facilityId:
        filters.append(Referral.fromFacilityId == user.facilityId)
    elif query.facilityId:
        filters.append(Referral.toFacilityId == query.facilityId)

    for item in filters:
        stmt = stmt.where(item)
        count_stmt = count_stmt.where(item)

    total = (await db.execute(count_stmt)).scalar_one()
    items = list(
        (
            await db.execute(
                stmt.order_by(Referral.urgency.asc(), Referral.createdAt.desc())
                .offset((query.page - 1) * query.pageSize)
                .limit(query.pageSize)
            )
        )
        .scalars()
        .unique()
    )
    return {
        "items": items,
        "total": total,
        "page": query.page,
        "pageSize": query.pageSize,
        "totalPages": (total + query.pageSize - 1) // query.pageSize,
    }


async def update_status(referral_id: str, data: UpdateStatusIn, user: User, db: AsyncSession) -> Referral:
    referral = await get_referral(referral_id, user, db)
    if user.facilityId and referral.toFacilityId != user.facilityId:
        raise forbidden("You can only update referrals sent to your facility")
    if data.status not in ALLOWED_TRANSITIONS.get(referral.status, []):
        raise unprocessable(f"Cannot transition from {referral.status} to {data.status}", "INVALID_TRANSITION")
    allowed_roles = VALID_STATUS_ROLES.get(data.status)
    if allowed_roles and user.role not in allowed_roles:
        raise forbidden("Your role cannot perform this status transition")

    referral.status = data.status
    db.add(ReferralStatusLog(referralId=referral.id, status=data.status, changedById=user.id, reason=data.reason, altFacilityId=data.altFacilityId))
    await db.commit()
    return await get_referral(referral_id, user, db)


async def record_outcome(referral_id: str, data: RecordOutcomeIn, user: User, db: AsyncSession) -> ReferralOutcome:
    referral = await get_referral(referral_id, user, db)
    if referral.status != ReferralStatus.PATIENT_ARRIVED:
        raise unprocessable("Can only record outcome when patient has arrived", "INVALID_STATE")
    referral.status = ReferralStatus.OUTCOME_RECORDED
    db.add(ReferralStatusLog(referralId=referral.id, status=ReferralStatus.OUTCOME_RECORDED, changedById=user.id))
    outcome = ReferralOutcome(
        referralId=referral.id,
        outcomeType=data.outcomeType,
        confirmedDiagnosis=data.confirmedDiagnosis,
        treatmentSummary=data.treatmentSummary,
        recordedById=user.id,
    )
    db.add(outcome)
    await db.commit()
    await db.refresh(outcome)
    return outcome
