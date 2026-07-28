from math import atan2, cos, radians, sin, sqrt

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.errors import not_found
from app.core.redis import RedisKeys, cache_get_json, cache_set_json, get_redis
from app.models.domain import (
    ConditionSpecialtyMap,
    Facility,
    FacilityAvailability,
    FacilitySpecialty,
    MandalGps,
)
from app.models.enums import FacilityTier, ReferralUrgency
from app.schemas.facilities import AvailabilityUpdateIn

TIER_PRIORITY: dict[FacilityTier, int] = {
    FacilityTier.SC: 6,
    FacilityTier.PHC: 5,
    FacilityTier.CHC: 4,
    FacilityTier.SDH: 3,
    FacilityTier.DH: 2,
    FacilityTier.MH: 1,
}


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    radius = 6371
    dlat = radians(lat2 - lat1)
    dlng = radians(lng2 - lng1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlng / 2) ** 2
    return radius * 2 * atan2(sqrt(a), sqrt(1 - a))


async def find_facilities(
    condition_id: str, mandal_code: str, urgency: ReferralUrgency, db: AsyncSession
) -> list[dict]:
    cache_key = RedisKeys.analytics_cache(f"finder:{condition_id}:{mandal_code}:{urgency.value}")
    cached = await cache_get_json(cache_key)
    if cached:
        return cached

    mandal = (
        await db.execute(select(MandalGps).where(MandalGps.mandalCode == mandal_code))
    ).scalar_one_or_none()
    if not mandal:
        raise not_found("Mandal not found", "MANDAL_NOT_FOUND")

    condition = await db.get(ConditionSpecialtyMap, condition_id)
    if not condition:
        raise not_found("Condition not found", "CONDITION_NOT_FOUND")

    stmt = (
        select(Facility)
        .join(FacilitySpecialty)
        .where(Facility.isActive.is_(True))
        .where(FacilitySpecialty.specialtyId == condition.specialtyId)
        .where(FacilitySpecialty.isAvailable.is_(True))
        .options(selectinload(Facility.availability), selectinload(Facility.specialties).selectinload(FacilitySpecialty.specialty))
    )
    facilities = list((await db.execute(stmt)).scalars().unique())

    results = []
    for facility in facilities:
        availability = facility.availability
        distance = round(
            haversine_km(float(mandal.lat), float(mandal.lng), float(facility.lat), float(facility.lng)),
            1,
        )
        results.append(
            {
                "id": facility.id,
                "name": facility.name,
                "nameTe": facility.nameTe,
                "tier": facility.tier,
                "facilityCode": facility.facilityCode,
                "address": facility.address,
                "district": facility.district,
                "phone": facility.phone,
                "availableBeds": availability.availableBeds if availability else 0,
                "icuBeds": availability.icuBeds if availability else None,
                "ventilators": availability.ventilators if availability else None,
                "bloodBankAvailable": availability.bloodBankAvailable if availability else False,
                "oxygenAvailable": availability.oxygenAvailable if availability else False,
                "distanceKm": distance,
                "specialties": [item.specialty.name for item in facility.specialties if item.isAvailable],
                "emergencyAvailable": facility.emergencyAvailable,
            }
        )

    if urgency == ReferralUrgency.EMERGENCY:
        results.sort(key=lambda item: item["distanceKm"])
    else:
        results.sort(key=lambda item: (TIER_PRIORITY[item["tier"]], item["distanceKm"]))

    await cache_set_json(cache_key, 300, results)
    return results


async def get_facility(facility_id: str, db: AsyncSession) -> Facility:
    facility = await db.get(Facility, facility_id)
    if not facility:
        raise not_found("Facility not found", "FACILITY_NOT_FOUND")
    return facility


async def update_availability(
    facility_id: str, updated_by_id: str, data: AvailabilityUpdateIn, db: AsyncSession
) -> FacilityAvailability:
    await get_facility(facility_id, db)
    existing = (
        await db.execute(select(FacilityAvailability).where(FacilityAvailability.facilityId == facility_id))
    ).scalar_one_or_none()
    values = data.model_dump(exclude_unset=True)
    if existing:
        for key, value in values.items():
            setattr(existing, key, value)
        existing.updatedById = updated_by_id
        record = existing
    else:
        record = FacilityAvailability(facilityId=facility_id, updatedById=updated_by_id, **values)
        db.add(record)
    await db.commit()
    await db.refresh(record)
    try:
        keys = await get_redis().keys(RedisKeys.analytics_cache("finder:*"))
        if keys:
            await get_redis().delete(*keys)
    except Exception:
        pass
    return record


async def list_conditions(db: AsyncSession) -> list[ConditionSpecialtyMap]:
    result = await db.execute(
        select(ConditionSpecialtyMap).options(selectinload(ConditionSpecialtyMap.specialty)).order_by(ConditionSpecialtyMap.conditionLabel)
    )
    return list(result.scalars())


async def list_mandals(db: AsyncSession, district: str | None = None) -> list[MandalGps]:
    stmt = select(MandalGps).order_by(MandalGps.district, MandalGps.mandalName)
    if district:
        stmt = stmt.where(MandalGps.district == district)
    return list((await db.execute(stmt)).scalars())

