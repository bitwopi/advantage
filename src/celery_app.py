from celery import Celery
import os

# Настройки подключения
RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672//")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/2")

celery_app = Celery(
    "event_processor",
    broker=RABBITMQ_URL,
    backend=REDIS_URL,
    broker_connection_retry_on_startup=True,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Europe/Moscow",
    enable_utc=True,
    
    # Важные настройки для надёжности
    task_acks_late=True,           
    worker_prefetch_multiplier=1,  
    task_reject_on_worker_lost=True,
    task_track_started=True,
    
    task_time_limit=60,
    task_soft_time_limit=50,
)