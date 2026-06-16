import json
from datetime import timedelta
from typing import List

from redis import Redis


from src.schemas.schemas import ClickEvent, PaymentEvent


class RedisService:
    def __init__(self, client: Redis, ttl: int = 30):
        self.client: Redis = client
        self.ttl: int = ttl

    # === Клики ===
    async def save_click(self, click: ClickEvent) -> bool:
        key = f"click:{click.clid}"
        if await self.client.exists(key):
            return False
        
        data = click.model_dump(mode="json")
        await self.client.set(key, json.dumps(data), ex=timedelta(days=self.ttl))
        return True

    async def get_click(self, clid: str) -> ClickEvent | None:
        data = await self.client.get(f"click:{clid}")
        if not data:
            return None
        return ClickEvent.model_validate(json.loads(data))

    async def remove_click(self, clid: str):
        await self.client.delete(f"click:{clid}")

    # === Покупки ===
    async def save_pending_purchase(self, purchase: PaymentEvent):
        key = f"pending_purchases:{purchase.clid}"
        score = purchase.ts.timestamp()
        purchase_dict = purchase.model_dump(mode="json")
        await self.client.zadd(key, {json.dumps(purchase_dict): score})
        await self.client.expire(key, timedelta(days=self.ttl))

    async def get_pending_purchases(self, clid: str) -> List[PaymentEvent]:
        key = f"pending_purchases:{clid}"
        items = await self.client.zrange(key, 0, -1)
        return [PaymentEvent.model_validate(json.loads(item)) for item in items]

    async def remove_pending_purchases(self, clid: str):
        await self.client.delete(f"pending_purchases:{clid}")