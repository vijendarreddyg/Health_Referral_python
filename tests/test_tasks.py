from app.tasks.escalation_tasks import escalate_referral
from app.tasks.import_tasks import process_facility_import
from app.tasks.notification_tasks import dispatch_notification
from app.tasks.pdf_tasks import generate_referral_pdf
from app.tasks.sms_retry_tasks import retry_sms


def test_task_placeholders():
    assert escalate_referral("r")["referralId"] == "r"
    assert generate_referral_pdf("r")["status"] == "placeholder"
    assert dispatch_notification({"id": "n"})["payload"]["id"] == "n"
    assert retry_sms({"id": "s"})["payload"]["id"] == "s"
    assert process_facility_import("i")["importLogId"] == "i"

