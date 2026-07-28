from types import SimpleNamespace

import pytest

from app.core.errors import AppError
from app.core.redis import RedisKeys
from app.models.domain import ConditionSpecialtyMap, Facility, Patient
from app.models.enums import FacilityTier, OutcomeType, ReferralStatus, ReferralUrgency, Role, Sex
from app.schemas.facilities import AvailabilityUpdateIn
from app.schemas.patients import PatientCreateIn, PatientSearchQuery
from app.schemas.referrals import CreateReferralIn, RecordOutcomeIn, UpdateStatusIn
from app.services import auth_service, facility_service, patient_service, referral_service
from tests.fakes import FakeDb, FakeRedis, ScalarResult, facility, referral, user


@pytest.mark.asyncio
async def test_auth_service_request_verify_logout(monkeypatch):
    db = FakeDb()
    redis = FakeRedis()
    active_user = user(role=Role.MEDICAL_OFFICER, facility=SimpleNamespace(name="PHC"))

    async def find_user(_db, _hash):
        return active_user

    monkeypatch.setattr(auth_service, "get_user_by_mobile_hash", find_user)
    requested = await auth_service.request_otp("9876543210", db, redis)
    assert requested["expiresInSeconds"] == 300
    otp_key = RedisKeys.otp(auth_service.hash_mobile("9876543210"))
    otp = redis.store[otp_key]
    verified = await auth_service.verify_otp("9876543210", otp, db, redis)
    assert verified["user"]["role"] == Role.MEDICAL_OFFICER
    await auth_service.logout(verified["token"], redis)
    assert any(key.startswith("jwt_blocklist:") for key in redis.store)


@pytest.mark.asyncio
async def test_auth_service_errors(monkeypatch):
    db = FakeDb()
    redis = FakeRedis()

    async def missing_user(_db, _hash):
        return None

    monkeypatch.setattr(auth_service, "get_user_by_mobile_hash", missing_user)
    with pytest.raises(AppError) as exc:
        await auth_service.request_otp("9876543210", db, redis)
    assert exc.value.code == "MOBILE_NOT_REGISTERED"

    async def active_user(_db, _hash):
        return user(isActive=True)

    monkeypatch.setattr(auth_service, "get_user_by_mobile_hash", active_user)
    await auth_service.request_otp("9876543210", db, redis)
    await auth_service.request_otp("9876543210", db, redis)
    await auth_service.request_otp("9876543210", db, redis)
    with pytest.raises(AppError) as rate_exc:
        await auth_service.request_otp("9876543210", db, redis)
    assert rate_exc.value.code == "OTP_RATE_LIMIT_EXCEEDED"
    with pytest.raises(AppError) as expired:
        await auth_service.verify_otp("9000000000", "123456", db, redis)
    assert expired.value.code == "OTP_EXPIRED"


@pytest.mark.asyncio
async def test_patient_service_register_search_and_get():
    creator = user(id="creator-1")
    payload = PatientCreateIn(
        name="Patient",
        sex=Sex.FEMALE,
        age=30,
        mobile="9876543210",
        address="Village road",
        mandalCode="M001",
        district="District",
    )
    db = FakeDb(execute_results=[ScalarResult(None)])
    patient = await patient_service.register_patient(payload, creator, db)
    assert patient.createdById == "creator-1"
    assert db.committed

    existing = SimpleNamespace(id="existing")
    dup_db = FakeDb(execute_results=[ScalarResult(existing)])
    with pytest.raises(AppError) as exc:
        await patient_service.register_patient(payload, creator, dup_db)
    assert exc.value.code == "PATIENT_ALREADY_EXISTS"

    found_db = FakeDb(execute_results=[ScalarResult(existing), ScalarResult(values=[existing])])
    assert await patient_service.search_patients(PatientSearchQuery(mobile="9876543210"), found_db) == [existing]
    named = await patient_service.search_patients(
        PatientSearchQuery(name="Pat", aadhaarLast4="1234"), found_db
    )
    assert named == [existing]
    get_db = FakeDb(get_map={"p1": existing})
    assert await patient_service.get_patient("p1", get_db) is existing
    with pytest.raises(AppError):
        await patient_service.get_patient("missing", FakeDb())


@pytest.mark.asyncio
async def test_facility_service_paths(monkeypatch):
    assert round(facility_service.haversine_km(17.0, 78.0, 17.1, 78.1), 1) > 0

    cached = [{"id": "cached"}]

    async def fake_cache_get(_key):
        return cached

    monkeypatch.setattr(facility_service, "cache_get_json", fake_cache_get)
    assert await facility_service.find_facilities("c", "m", ReferralUrgency.ROUTINE, FakeDb()) == cached

    async def no_cache(_key):
        return None

    saved = {}

    async def fake_cache_set(key, seconds, value):
        saved["value"] = value

    monkeypatch.setattr(facility_service, "cache_get_json", no_cache)
    monkeypatch.setattr(facility_service, "cache_set_json", fake_cache_set)
    availability = SimpleNamespace(
        availableBeds=5,
        icuBeds=1,
        ventilators=2,
        bloodBankAvailable=True,
        oxygenAvailable=True,
    )
    specialty = SimpleNamespace(name="Cardiology")
    fac = facility(
        id="f1",
        name="Far",
        tier=FacilityTier.DH,
        lat=17.2,
        lng=78.2,
        availability=availability,
        specialties=[SimpleNamespace(isAvailable=True, specialty=specialty)],
    )
    fac2 = facility(id="f2", name="Near", tier=FacilityTier.PHC, lat=17.01, lng=78.01)
    db = FakeDb(
        get_map={(ConditionSpecialtyMap, "c"): SimpleNamespace(specialtyId="s1")},
        execute_results=[
            ScalarResult(SimpleNamespace(lat=17.0, lng=78.0)),
            ScalarResult(values=[fac, fac2]),
        ],
    )
    results = await facility_service.find_facilities("c", "m", ReferralUrgency.EMERGENCY, db)
    assert results[0]["id"] == "f2"
    assert saved["value"] == results
    with pytest.raises(AppError):
        await facility_service.find_facilities("c", "m", ReferralUrgency.ROUTINE, FakeDb(execute_results=[ScalarResult(None)]))

    one = facility(id="f-ok")
    assert await facility_service.get_facility("f-ok", FakeDb(get_map={(Facility, "f-ok"): one})) is one
    with pytest.raises(AppError):
        await facility_service.get_facility("missing", FakeDb())

    redis = SimpleNamespace(keys=lambda _p: [], delete=lambda *_k: None)
    monkeypatch.setattr(facility_service, "get_redis", lambda: redis)
    update_db = FakeDb(get_map={(Facility, "f-ok"): one}, execute_results=[ScalarResult(None)])
    record = await facility_service.update_availability(
        "f-ok", "u1", AvailabilityUpdateIn(availableBeds=7), update_db
    )
    assert record.availableBeds == 7
    existing = SimpleNamespace(availableBeds=1, updatedById="old")
    existing_db = FakeDb(get_map={(Facility, "f-ok"): one}, execute_results=[ScalarResult(existing)])
    updated = await facility_service.update_availability(
        "f-ok", "u2", AvailabilityUpdateIn(availableBeds=8), existing_db
    )
    assert updated.availableBeds == 8

    list_db = FakeDb(execute_results=[ScalarResult(values=[SimpleNamespace(id="c")]), ScalarResult(values=[SimpleNamespace(id="m")])])
    assert len(await facility_service.list_conditions(list_db)) == 1
    assert len(await facility_service.list_mandals(list_db, "District")) == 1


@pytest.mark.asyncio
async def test_referral_service_status_and_outcome(monkeypatch):
    receiver = user(id="u2", role=Role.SPECIALIST, facilityId="facility-2")
    ref = referral(status=ReferralStatus.CREATED)

    async def fake_get_referral(_id, _user, _db):
        return ref

    monkeypatch.setattr(referral_service, "get_referral", fake_get_referral)
    updated = await referral_service.update_status(
        "ref-1", UpdateStatusIn(status=ReferralStatus.ACKNOWLEDGED), receiver, FakeDb()
    )
    assert updated.status == ReferralStatus.ACKNOWLEDGED

    with pytest.raises(AppError) as invalid:
        await referral_service.update_status(
            "ref-1", UpdateStatusIn(status=ReferralStatus.OUTCOME_RECORDED), receiver, FakeDb()
        )
    assert invalid.value.code == "INVALID_TRANSITION"

    ref.status = ReferralStatus.PATIENT_ARRIVED
    outcome = await referral_service.record_outcome(
        "ref-1",
        RecordOutcomeIn(outcomeType=OutcomeType.ADMITTED, confirmedDiagnosis="Dx"),
        receiver,
        FakeDb(),
    )
    assert outcome.outcomeType == OutcomeType.ADMITTED

    ref.status = ReferralStatus.CREATED
    with pytest.raises(AppError):
        await referral_service.record_outcome(
            "ref-1", RecordOutcomeIn(outcomeType=OutcomeType.ADMITTED), receiver, FakeDb()
        )


@pytest.mark.asyncio
async def test_referral_service_create_get_and_list(monkeypatch):
    creator = user(id="u1", role=Role.MEDICAL_OFFICER, facilityId="from")
    payload = CreateReferralIn(
        patientId="p1",
        toFacilityId="to",
        chiefComplaint="Severe chest pain",
        reasonForReferral="Needs specialist",
        urgency=ReferralUrgency.URGENT,
    )
    with pytest.raises(AppError) as no_facility:
        await referral_service.create_referral(payload, user(facilityId=None), FakeDb())
    assert no_facility.value.code == "NO_FACILITY_ASSIGNED"

    async def fake_code(_facility_code, _db):
        return "TS-PHC-2026-00000001"

    async def fake_get(referral_id, _user, _db):
        return referral(id=referral_id)

    monkeypatch.setattr(referral_service, "generate_referral_code", fake_code)
    monkeypatch.setattr(referral_service, "get_referral", fake_get)
    db = FakeDb(
        get_map={
            (Facility, "from"): facility(id="from", facilityCode="PHC"),
            (Facility, "to"): facility(id="to"),
            (Patient, "p1"): SimpleNamespace(id="p1"),
        },
        execute_results=[],
    )
    created = await referral_service.create_referral(payload, creator, db)
    assert created.id
    assert db.flushed and db.committed

    missing_db = FakeDb(get_map={(Facility, "from"): None})
    with pytest.raises(AppError):
        await referral_service.create_referral(payload, creator, missing_db)

    existing = referral(id="existing")
    idem_payload = payload.model_copy(update={"clientGeneratedId": "11111111-1111-1111-1111-111111111111"})
    idem_db = FakeDb(
        get_map={
            (Facility, "from"): facility(id="from", facilityCode="PHC"),
            (Facility, "to"): facility(id="to"),
            (Patient, "p1"): SimpleNamespace(id="p1"),
        },
        execute_results=[ScalarResult(existing)],
    )
    assert await referral_service.create_referral(idem_payload, creator, idem_db) is existing

    code_db = FakeDb(execute_results=[ScalarResult(existing)])
    assert await referral_service.get_referral_by_code("CODE", code_db) is existing
    with pytest.raises(AppError):
        await referral_service.get_referral_by_code("NONE", FakeDb(execute_results=[ScalarResult(None)]))

    list_db = FakeDb(execute_results=[ScalarResult(1), ScalarResult(values=[existing])])
    listed = await referral_service.list_referrals(
        referral_service.ListReferralQuery(page=1, pageSize=20), creator, list_db
    )
    assert listed["total"] == 1

