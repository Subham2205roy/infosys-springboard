"""Celery application and Beat scheduler configuration for billing cycle engine."""

import os
from celery import Celery
from celery.schedules import crontab

# Celery Broker and Backend URLs (configured via environment or defaults to local redis)
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery(
    "billing_engine",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["app.tasks.billing_tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    broker_connection_retry_on_startup=True,
    beat_schedule={
        "process-due-billing-cycles-hourly": {
            "task": "app.tasks.billing_tasks.process_billing_cycles_task",
            "schedule": crontab(minute=0),  # runs every hour at minute 0
        },
        "check-trial-expirations-daily": {
            "task": "app.tasks.billing_tasks.process_trial_expirations_task",
            "schedule": crontab(minute=30, hour=0),  # runs daily at 00:30 UTC
        },
    },
)
