from types import SimpleNamespace

import pytest

from app.api.routers import (
    admin,
    ambulance,
    analytics,
    attachments,
    auth,
    esanjeevani,
    facilities,
    fhir,
    imports,
    notifications,
    patients,
    referrals,
)
from app.models.domain import (
    AmbulanceRequest,
    ImportLog,
    ReferralAttachment,
    TeleconsultSession,
    User,
)
from app.models.enums import (
    AmbulanceStatus,
    ReferralStatus,
    ReferralUrgency,
    Role,
    Sex,
)
from app.schemas.admin import CreateUserIn, UpdateUserIn
from app.schemas.attachments import ConfirmUploadIn, PresignUploadIn
from app.schemas.auth import RequestOtpIn, VerifyOtpIn
from app.schemas.facilities import AvailabilityUpdateIn, FacilitySearchQuery
from app.schemas.patients import PatientCreateIn, PatientSearchQuery
from app.schemas.referrals import (
    CreateReferralIn,
    ListReferralQuery,
    RecordOutcomeIn,
    UpdateStatusIn,
)
from tests.fakes import FakeDb, FakeRedis, ScalarResult, facility, user


@pytest.mark.asyncio
async def test_auth_routes(monkeypatch):
    async def fake_request(mobile, db, redis):
        return {"mobile": mobile}

    async def fake_verify(mobile, otp, db, redis):
        return {"token": "t", "user": {"mobile": mobile, "otp": otp}}

    called = {}

    async def fake_logout(token, redis):
        called["token"] = token

    monkeypatch.setattr(auth.auth_service, "request_otp", fake_request)
    monkeypatch.setattr(auth.auth_service, "verify_otp", fake_verify)
    monkeypatch.setattr(auth.auth_service, "logout", fake_logout)
    assert await auth.request_otp(RequestOtpIn(mobile="9876543210"), FakeDb(), FakeRedis()) == {"mobile": "9876543210"}
    assert (await auth.verify_otp(VerifyOtpIn(mobile="9876543210", otp="123456"), FakeDb(), FakeRedis()))["token"] == "t"
    assert await auth.logout(SimpleNamespace(credentials="token"), FakeRedis(), user())
    assert called["token"] == "token"
    assert (await auth.me(user(role=Role.ANM_ASHA)))["user"]["role"] == Role.ANM_ASHA


@pytest.mark.asyncio
async def test_patient_facility_referral_routes(monkeypatch):
    async def one(*_args):
        return SimpleNamespace(id="one")

    async def many(*_args):
        return [SimpleNamespace(id="one")]

    monkeypatch.setattr(patients.patient_service, "register_patient", one)
    monkeypatch.setattr(patients.patient_service, "search_patients", many)
    monkeypatch.setattr(patients.patient_service, "get_patient", one)
    patient_payload = PatientCreateIn(
        name="Patient",
        sex=Sex.MALE,
        age=22,
        address="Village road",
        mandalCode="M1",
        district="D",
    )
    assert (await patients.register_patient(patient_payload, FakeDb(), user()))["data"].id == "one"
    assert len((await patients.search_patients(PatientSearchQuery(mobile="9876543210"), FakeDb(), user()))["data"]) == 1
    assert (await patients.get_patient("p1", FakeDb(), user()))["data"].id == "one"

    monkeypatch.setattr(facilities.facility_service, "list_conditions", many)
    monkeypatch.setattr(facilities.facility_service, "list_mandals", many)
    monkeypatch.setattr(facilities.facility_service, "find_facilities", many)
    monkeypatch.setattr(facilities.facility_service, "get_facility", one)
    monkeypatch.setattr(facilities.facility_service, "update_availability", one)
    assert len((await facilities.conditions(FakeDb(), user()))["data"]) == 1
    assert len((await facilities.mandals("D", FakeDb(), user()))["data"]) == 1
    query = FacilitySearchQuery(conditionId="c", mandalCode="m", urgency=ReferralUrgency.ROUTINE)
    assert len((await facilities.search_facilities(query, FakeDb(), user()))["data"]) == 1
    assert (await facilities.get_facility("f", FakeDb(), user()))["data"].id == "one"
    assert (await facilities.update_availability("f", AvailabilityUpdateIn(availableBeds=1), FakeDb(), user()))["data"].id == "one"

    monkeypatch.setattr(referrals.referral_service, "create_referral", one)
    monkeypatch.setattr(referrals.referral_service, "list_referrals", one)
    monkeypatch.setattr(referrals.referral_service, "get_referral_by_code", one)
    monkeypatch.setattr(referrals.referral_service, "get_referral", one)
    monkeypatch.setattr(referrals.referral_service, "update_status", one)
    monkeypatch.setattr(referrals.referral_service, "record_outcome", one)
    create = CreateReferralIn(
        patientId="p",
        toFacilityId="f",
        chiefComplaint="Severe pain",
        reasonForReferral="Special care",
        urgency=ReferralUrgency.URGENT,
    )
    assert (await referrals.create_referral(create, FakeDb(), user()))["data"].id == "one"
    assert (await referrals.list_referrals(ListReferralQuery(), FakeDb(), user())).id == "one"
    assert (await referrals.get_by_code("code", FakeDb(), user()))["data"].id == "one"
    assert (await referrals.get_referral("r", FakeDb(), user()))["data"].id == "one"
    assert (await referrals.update_status("r", UpdateStatusIn(status=ReferralStatus.ACKNOWLEDGED), FakeDb(), user()))["data"].id == "one"
    outcome = RecordOutcomeIn(outcomeType="ADMITTED")
    assert (await referrals.record_outcome("r", outcome, FakeDb(), user()))["data"].id == "one"
    assert (await referrals.download_pdf("r", user()))["data"]["referralId"] == "r"


@pytest.mark.asyncio
async def test_attachment_notification_admin_routes():
    db = FakeDb()
    assert (await attachments.presign_upload("r", PresignUploadIn(fileName="x.pdf", mimeType="application/pdf", sizeBytes=10), user()))["data"]["s3Key"]
    confirmed = await attachments.confirm_upload(
        "r",
        ConfirmUploadIn(s3Key="k", fileName="x.pdf", mimeType="application/pdf", fileSizeKb=1),
        db,
        user(),
    )
    assert isinstance(confirmed["data"], ReferralAttachment)
    item = SimpleNamespace(id="a", referralId="r")
    assert (await attachments.list_attachments("r", FakeDb(execute_results=[ScalarResult(values=[item])]), user()))["data"] == [item]
    del_db = FakeDb(get_map={(ReferralAttachment, "a"): item})
    await attachments.delete_attachment("r", "a", del_db, user())
    assert del_db.deleted == [item]

    note = SimpleNamespace(id="n", userId="u", isRead=False)
    note_db = FakeDb(execute_results=[ScalarResult(values=[note]), ScalarResult(1)])
    assert (await notifications.sse_stream(user()))["data"]["message"]
    assert (await notifications.list_notifications(note_db, user(id="u")))["unread"] == 1
    assert await notifications.mark_one_read("n", FakeDb(), user(id="u"))
    assert await notifications.mark_all_read(FakeDb(), user(id="u"))

    admin_user = user(id="admin", role=Role.STATE_ADMIN)
    assert (await admin.list_users(FakeDb(execute_results=[ScalarResult(values=[admin_user])]), admin_user))["data"]
    created = await admin.create_user(
        CreateUserIn(mobile="9876543210", name="New User", role=Role.ANM_ASHA),
        FakeDb(),
        admin_user,
    )
    assert isinstance(created["data"], User)
    target = user(id="target")
    updated = await admin.update_user("target", UpdateUserIn(name="Updated"), FakeDb(get_map={(User, "target"): target}), admin_user)
    assert updated["data"].name == "Updated"
    deact_db = FakeDb(get_map={(User, "target"): target})
    await admin.deactivate_user("target", deact_db, admin_user)
    assert target.isActive is False
    assert (await admin.list_facilities(FakeDb(execute_results=[ScalarResult(values=[facility()])]), admin_user))["data"]


@pytest.mark.asyncio
async def test_integration_placeholder_routes(monkeypatch):
    requester = user(id="u", role=Role.MEDICAL_OFFICER)
    amb = await ambulance.request_ambulance("r", FakeDb(), requester)
    assert isinstance(amb["data"], AmbulanceRequest)
    assert (await ambulance.ambulance_status("r", FakeDb(execute_results=[ScalarResult(SimpleNamespace(status="REQUESTED"))]), requester))["data"]
    monkeypatch.setattr(ambulance.get_settings(), "emri_webhook_secret", "secret")
    webhook_db = FakeDb(get_map={"amb-1": SimpleNamespace(id="amb-1", status=AmbulanceStatus.REQUESTED)})
    assert await ambulance.ambulance_webhook({"referenceId": "amb-1", "status": "ARRIVED"}, "secret", webhook_db)

    tele = await esanjeevani.launch({"patientId": "p"}, FakeDb(), requester)
    assert isinstance(tele["data"], TeleconsultSession)
    session = SimpleNamespace(id="s", outcome=None, outcomeNotes=None)
    assert await esanjeevani.record_outcome("s", {"outcome": "MANAGED", "outcomeNotes": "ok"}, FakeDb(get_map={(TeleconsultSession, "s"): session}), requester)
    assert session.outcome == "MANAGED"

    import_user = user(id="u", role=Role.STATE_ADMIN)
    upload = SimpleNamespace(filename="facilities.xlsx")
    assert (await imports.import_facilities(True, upload, FakeDb(), import_user))["data"]["validCount"] == 0
    imported = await imports.import_facilities(False, upload, FakeDb(), import_user)
    assert imported["data"]["importLogId"] is not None
    assert (await imports.import_status("i", FakeDb(get_map={(ImportLog, "i"): SimpleNamespace(id="i")}), import_user))["data"].id == "i"
    assert (await imports.import_template(import_user))["columns"]
    assert (await analytics.district_analytics(None, user(district="D")))["district"] == "D"
    assert (await analytics.state_analytics(user()))["state"] == "Telangana"


@pytest.mark.asyncio
async def test_fhir_routes():
    response = SimpleNamespace(headers={})
    meta = await fhir.metadata(response)
    assert meta["resourceType"] == "CapabilityStatement"
    resource = await fhir.read_resource("Patient", "p1", response, user(role=Role.STATE_ADMIN))
    assert resource == {"resourceType": "Patient", "id": "p1"}

