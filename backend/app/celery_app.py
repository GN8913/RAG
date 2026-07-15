from celery import Celery
from celery.schedules import crontab

from app.config import settings

app = Celery(
    "tcm_rag",
    broker=settings.redis_url,
    backend=settings.redis_url,
)

app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Shanghai",
    enable_utc=False,
    imports=["app.tasks.sampling", "app.tasks.maintenance"],
)

app.conf.beat_schedule = {
    "daily-sampling": {
        "task": "app.tasks.sampling.run_daily_sampling",
        "schedule": crontab(hour=2, minute=0),
    },
    "check-index-health": {
        "task": "app.tasks.maintenance.check_index_health",
        "schedule": crontab(hour=3, minute=0),
    },
}
