from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import conflict, not_found
from app.core.security import hash_mobile, mobile_last_four
from app.models.domain import Patient, User
from app.schemas.patients import PatientCreateIn, PatientSearchQuery


async def register_patient(data: PatientCreateIn, created_by: User, db: AsyncSession) -> Patient:
    mobile_hash = hash_mobile(data.mobile) if data.mobile else None
    if mobile_hash:
        existing = (
            await db.execute(select(Patient).where(Patient.mobileHash == mobile_hash))
        ).scalar_one_or_none()
        if existing:
            raise conflict(
                "Patient already registered with this mobile number",
                "PATIENT_ALREADY_EXISTS",
                {"patientId": existing.id},
            )

    patient = Patient(
        name=data.name,
        nameTe=data.nameTe,
        sex=data.sex,
        age=data.age,
        mobileHash=mobile_hash,
        mobileLastFour=mobile_last_four(data.mobile) if data.mobile else None,
        aadhaarLast4=data.aadhaarLast4,
        address=data.address,
        mandalCode=data.mandalCode,
        district=data.district,
        village=data.village,
        createdById=created_by.id,
    )
    db.add(patient)
    await db.commit()
    await db.refresh(patient)
    return patient


async def search_patients(query: PatientSearchQuery, db: AsyncSession) -> list[Patient]:
    if query.mobile:
        mobile_hash = hash_mobile(query.mobile)
        result = await db.execute(select(Patient).where(Patient.mobileHash == mobile_hash))
        patient = result.scalar_one_or_none()
        return [patient] if patient else []

    result = await db.execute(
        select(Patient)
        .where(Patient.aadhaarLast4 == query.aadhaarLast4)
        .where(Patient.name.ilike(f"%{query.name}%"))
        .limit(10)
    )
    return list(result.scalars())


async def get_patient(patient_id: str, db: AsyncSession) -> Patient:
    patient = await db.get(Patient, patient_id)
    if not patient:
        raise not_found("Patient not found", "PATIENT_NOT_FOUND")
    return patient

