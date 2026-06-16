# tasks/advantage_tasks.py
from celery_app import celery_app
import httpx
import logging
from typing import Dict

logger = logging.getLogger(__name__)


@celery_app.task(
    bind=True,
    name="advantage.send_event",
    max_retries=20,
    default_retry_delay=10,
    retry_backoff=True,
    retry_jitter=True,
    acks_late=True,
)
def send_to_advantage_task(self, payload: Dict):
    """Отправка события в AdVantage"""
    try:
        url = "https://my.advantage.com/api/v3/click/"
        headers = {
            "Authorization": "Bearer YOUR_TOKEN_HERE",
            "Content-Type": "application/json"
        }

        with httpx.Client(timeout=15.0) as client:
            response = client.post(url, json=payload, headers=headers)

        if response.status_code == 200:
            logger.info(f"Успешно отправлено в AdVantage | clid={payload.get('clid')}")
            return {"status": "success", "clid": payload.get("clid")}

        else:
            logger.warning(f"AdVantage вернул {response.status_code}: {response.text[:200]}")
            raise Exception(f"HTTP status {response.status_code}")

    except Exception as e:
        logger.error(f"Ошибка отправки clid={payload.get('clid')}: {e}")
        raise self.retry(exc=e)