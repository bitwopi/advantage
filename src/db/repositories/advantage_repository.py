from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from src.db.models.advantage import AdVantage
from typing import List


class AdVantageRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(self, outbox: AdVantage):
        self.session.add(outbox)
        await self.session.commit()
        await self.session.refresh(outbox)
        return outbox

    async def get_pending(self, limit: int = 50) -> List[AdVantage]:
        stmt = select(AdVantage).where(AdVantage.status == "pending").limit(limit)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def mark_as_success(self, ad_id: int):
        stmt = update(AdVantage).where(AdVantage.id == ad_id).values(
            status="success",
            last_attempt=datetime.now()
        )
        await self.session.execute(stmt)
        await self.session.commit()

    async def increment_attempts(self, ad_id: int):
        stmt = update(AdVantage).where(AdVantage.id == ad_id).values(
            attempts=AdVantage.attempts + 1,
            last_attempt=datetime.now()
        )
        await self.session.execute(stmt)
        await self.session.commit()