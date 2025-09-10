from celery import Celery
from app.app.config import settings

celery_app = Celery(
    "internship",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.autodiscover_tasks(['app.tasks'])
from app.tasks import command  # run_system_command task'ını kayda al
celery_app.autodiscover_tasks(['app.tasks'])
from app.tasks import command, crawl

