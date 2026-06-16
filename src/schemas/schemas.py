from pydantic import BaseModel
from datetime import datetime

class ClickEvent(BaseModel):
    clid: str
    ad_id: int
    click_spend: float
    ts: datetime

    class Config:
        from_attributes = True


class PaymentEvent(BaseModel):
    clid: str
    payout: float
    ts: datetime

    class Config:
        from_attributes = True



class AdvantagePayload(BaseModel):
    clid: str
    payout: float
    click_spend: float
    click_ts: datetime
    payment_ts: datetime
    payout_currency: str
    click_spend_currency: str
    
    class Config:
        from_attributes = True
        
    @classmethod
    def from_events(cls, click: ClickEvent, purchase: PaymentEvent) -> "AdvantagePayload":
        """Создаёт AdvantagePayload из ClickEvent + PaymentEvent"""
        return cls(
            clid=click.clid,
            payout=purchase.payout,
            click_spend=click.click_spend,
            click_ts=click.ts,
            payment_ts=purchase.ts,
            payout_currency="USD",
            click_spend_currency="USD",
        )