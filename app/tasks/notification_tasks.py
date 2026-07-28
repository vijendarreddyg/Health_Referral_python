from app.tasks.celery_app import celery_app


@celery_app.task(name="app.tasks.notification_tasks.dispatch_notification")
def dispatch_notification(payload: dict) -> dict:
    return {"payload": payload, "status": "placeholder"}

