from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.models.item import Item
from app.schemas.item import ItemResponse, ItemCreate, ItemUpdate
from app.core.auth.dependencies import get_current_user
from app.core.auth.permissions import require_role, require_admin
from app.models.user import UserRole

router = APIRouter()

@router.post("/", response_model=ItemResponse, status_code=201)
async def create_item(payload: ItemCreate, db: AsyncSession = Depends(get_db), current_user = Depends(get_current_user)):

    if current_user.role == UserRole.user:
        user_id = current_user.id
    else:
        user_id = payload.user_id or current_user.id

    item = Item(
        **payload.model_dump(exclude={"user_id"}),
        user_id=user_id
    )
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item

@router.get("/{item_id}", response_model=ItemResponse)
async def get_item(item_id: int, db: AsyncSession = Depends(get_db), current_user = Depends(get_current_user)):#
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
        current_user = Depends(get_current_user)
):

    offset = (page - 1) * page_size
    query = select(Item)

    if current_user.role == UserRole.user:
        query = query.where(Item.user_id == current_user.id)
    result = await db.execute(query.order_by(Item.created_at.desc()).offset(offset).limit(page_size))
    items = result.scalars().all()

    return items


@router.patch("/{item_id}", response_model=ItemResponse)
async def update_item(
        item_id: int,
        payload: ItemUpdate,
        db: AsyncSession = Depends(get_db),
        current_user = Depends(get_current_user)
):
    result = await db.execute(select(Item).where(Item.id == item_id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(404, "Item not found")

   # if item.user_id != current_user.id and current_user.UserRole.user:
       # raise HTTPException(403, "User can only Update they own tasks")

    if current_user.role == UserRole.user:
        update_data = {"status": payload.status} if payload.status else {}
    else:
        update_data = payload.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(item, field, value)
    await db.commit()
    await db.refresh(item)
    return item


@router.put("/{item_id}", response_model=ItemResponse)
async def replace_item (
        item_id: int,
        payload: ItemCreate,
        db: AsyncSession = Depends(get_db),
        current_user = Depends(require_role(UserRole.admin, UserRole.superuser))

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
async def delete_item(item_id: int, db: AsyncSession = Depends(get_db), current_user = Depends(require_role(UserRole.admin, UserRole.superuser))):
    result = await db.execute(select(Item).where(Item.id == item_id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(404, "Item not found")
    await db.delete(item)
    await db.commit()
    return
