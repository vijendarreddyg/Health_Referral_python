from app.tasks.celery_app import celery_app


@celery_app.task(name="app.tasks.import_tasks.process_facility_import")
def process_facility_import(import_log_id: str) -> dict:
    return {"importLogId": import_log_id, "status": "placeholder"}

