from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.db.init_db import create_tables
from app.routers import items, auth, users


@asynccontextmanager
async def lifespan(app):
    await create_tables()
    yield

app = FastAPI(lifespan=lifespan)
app.include_router(auth.router, prefix="/api/v1")
app.include_router(items.router, prefix="/api/v1/items")
app.include_router(users.router, prefix="/api/v1/users")