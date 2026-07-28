from app.tasks.celery_app import celery_app


@celery_app.task(name="app.tasks.escalation_tasks.escalate_referral")
def escalate_referral(referral_id: str) -> dict:
    return {"referralId": referral_id, "status": "placeholder"}

