from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.models.item import Item
from app.schemas.item import ItemResponse, ItemCreate, ItemUpdate

router = APIRouter()

@router.post("/", response_model=ItemResponse, status_code=201)
async def create_item(payload: ItemCreate, db: AsyncSession = Depends(get_db)):
    item = Item(**payload.model_dump())
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item

@router.get("/{item_id}", response_model=ItemResponse)
async def get_item(item_id: int, db: AsyncSession = Depends(get_db)):#
    result = await db.execute(select(Item).where(Item.id == item_id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(404, "Item not found")
    return item

@router.get("/", response_model=list[ItemResponse])
async def list_items(
        page: int = 1,
        page_size: int = 10,
        db: AsyncSession = Depends(get_db),
):

    offset = (page - 1) * page_size
    result = await db.execute(
        select(Item)
        .order_by(Item.id.desc())
        .offset(offset)
        .limit(page_size)
    )
    items = result.scalars()

    return items

@router.patch("/{item_id}", response_model=ItemResponse)
async def update_item(
        item_id: int,
        payload: ItemUpdate,
        db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Item).where(Item.id == item_id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(404, "Item not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    await db.commit()
    await db.refresh(item)
    return item


@router.put("/{item_id}", response_model=ItemResponse)
async def replace_item (
        item_id: int,
        payload: ItemCreate,
        db: AsyncSession = Depends(get_db),

):
    result = await db.execute(select(Item).where(Item.id == item_id))
    item = result.scalar_one_or_none()

    if not item:
        raise HTTPException(404, "Item not found")

    for field, value in payload.model_dump().items():
        setattr(item, field, value)

    await db.commit()
    await db.refresh(item)
    return item

@router.delete("/{item_id}", status_code=204)
async def delete_item(item_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Item).where(Item.id == item_id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(404, "Item not found")
    await db.delete(item)
    await db.commit()
    return
