from celery import Celery

from app.core.config import get_settings

settings = get_settings()
celery_app = Celery("dhrs", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.task_routes = {
    "app.tasks.escalation_tasks.*": {"queue": "escalation"},
    "app.tasks.pdf_tasks.*": {"queue": "pdf"},
    "app.tasks.notification_tasks.*": {"queue": "notification"},
    "app.tasks.sms_retry_tasks.*": {"queue": "sms-retry"},
    "app.tasks.import_tasks.*": {"queue": "import"},
}

