from fastapi import APIRouter, Depends, HTTPException
from redis import Redis
from sqlalchemy.ext.asyncio import AsyncSession
from src.db.db import get_session
from src.db.repositories.advantage_repository import AdVantageRepository
from src.rdb.redis_client import get_redis
from src.schemas.schemas import ClickEvent, PaymentEvent, AdvantagePayload
from src.rdb.redis_service import RedisService
from src.db.models.advantage import AdVantage

router = APIRouter()

@router.post("/payment")
async def handle_payment(event: PaymentEvent,
                         redis: Redis=Depends(get_redis),
                         db_session: AsyncSession=Depends(get_session)):
    rdb = RedisService(redis)
    db = AdVantageRepository(db_session)
    try:
        await rdb.save_pending_purchase(event)
        
        click =  await rdb.get_click(event.clid)
        if click:
            payload = AdvantagePayload().from_events(click, event)
            ad = AdVantage(clid=event.clid, 
                           payload=payload.model_dump(),
                           status="pending")
            db.add(ad)
            await rdb.remove_pending_purchases(event.clid)

        return {"status": "ok", "message": "Payment processed"}
    
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail="Internal server error")
        
    
    
    
@router.post("/click")
async def handle_click(event: ClickEvent, 
                       redis: Redis=Depends(get_redis),
                       db_session: AsyncSession=Depends(get_session)):
    rdb = RedisService(redis)
    db = AdVantageRepository(db_session)
    try:
        saved =  await rdb.save_click(event)
        if not saved:
            return {"status": "ignored", "reason": "duplicate_click"}
        purchases = rdb.get_pending_purchases(event.clid)
        for p in purchases:
            payload = AdvantagePayload.from_events(event, p)
            ad = AdVantage(clid=event.clid, 
                           payload=payload.model_dump(),
                           status="pending")
            await db.add(ad)
            
        if purchases:
            rdb.remove_pending_purchases(event.clid)
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail="Internal server error")