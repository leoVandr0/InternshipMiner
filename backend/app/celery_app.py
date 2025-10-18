from celery import Celery
from celery.schedules import crontab
from app.config import settings
import logging

logger = logging.getLogger(__name__)

# Create Celery app
celery_app = Celery(
    "internship_miner",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

# Celery configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour
    task_soft_time_limit=3000,  # 50 minutes
)

# Celery beat schedule (periodic tasks)
celery_app.conf.beat_schedule = {
    'scrape-twitter-hourly': {
        'task': 'app.tasks.scrape_twitter_task',
        'schedule': crontab(minute=0),  # Every hour
    },
    'scrape-internshala-daily': {
        'task': 'app.tasks.scrape_internshala_task',
        'schedule': crontab(hour=9, minute=0),  # Daily at 9 AM
    },
    'scrape-linkedin-daily': {
        'task': 'app.tasks.scrape_linkedin_task',
        'schedule': crontab(hour=10, minute=0),  # Daily at 10 AM
    },
    'scrape-university-weekly': {
        'task': 'app.tasks.scrape_university_task',
        'schedule': crontab(day_of_week=1, hour=8, minute=0),  # Mondays at 8 AM
    },
}

# Auto-discover tasks
celery_app.autodiscover_tasks(['app'])
