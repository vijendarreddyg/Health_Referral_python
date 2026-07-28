from app.tasks.celery_app import celery_app


@celery_app.task(name="app.tasks.pdf_tasks.generate_referral_pdf")
def generate_referral_pdf(referral_id: str) -> dict:
    return {"referralId": referral_id, "status": "placeholder"}

