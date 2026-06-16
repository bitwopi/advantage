from fastapi import FastAPI
from src.db.db import engine, Base
import asyncio

app = FastAPI()

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)