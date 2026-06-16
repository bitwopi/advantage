from datetime import datetime
from sqlalchemy import String, Integer, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column
import uuid

from src.db.db import Base


class AdVantage(Base):
    __tablename__ = "advantage"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    
    event_id: Mapped[str] = mapped_column(
        String(36), 
        default=lambda: str(uuid.uuid4()), 
        unique=True, 
        nullable=False
    )
    
    clid: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    status: Mapped[str] = mapped_column(
        String(20), 
        default="pending", 
        nullable=False,
        index=True
    )  # pending | success | failed
    
    attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_attempt: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=datetime.now, 
        nullable=False
    )
    
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=datetime.now, 
        onupdate=datetime.now, 
        nullable=False
    )


    def __repr__(self):
        return f"<AdVantage {self.clid} {self.status}>"