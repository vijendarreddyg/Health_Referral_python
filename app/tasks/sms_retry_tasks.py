from app.tasks.celery_app import celery_app


@celery_app.task(name="app.tasks.sms_retry_tasks.retry_sms")
def retry_sms(payload: dict) -> dict:
    return {"payload": payload, "status": "placeholder"}

