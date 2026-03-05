from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.db.init_db import create_tables
from app.routers import items

@asynccontextmanager
async def lifespan(app):
    await create_tables()
    yield

app = FastAPI(lifespan=lifespan)
app.include_router(items.router, prefix="/api/v1/items")