from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.user import UserResponse, UserUpdate
from app.core.auth.permissions import require_role
from app.core.auth.dependencies import get_current_user

router = APIRouter(tags=["Users"])

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user



#LIST ALL USERS FOR SUPERUSER/ADMIN ONLY

@router.get("/", response_model=list[UserResponse])
async def list_users(
        db: AsyncSession = Depends(get_db),
        current_user:User = Depends(require_role(UserRole.superuser)),

):
    result = await db.execute(select(User))
    return result.scalars().all()



@router.patch("/{user_id}/deactivate", response_model=UserResponse)
async def deactivate_user(
        user_id: int,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(require_role(UserRole.superuser))
):
        result = await db.execute(select(User).where(User.id==user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(404, "User not found")
        if user.id == current_user.id:
            raise HTTPException(400, "You cannot deactivate yourself")
        user.is_active = False
        await db.commit()
        await db.refresh()
        return user


@router.patch("/{user_id}/role", response_model=UserResponse)
async def update_user_role(
        user_id: int,
        role: UserRole,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(require_role(UserRole.superuser))
):
    result = await db.execute(select(User).where(User.id==user_id))
    user = result.scalar_one_or_none()

    if not user:
     raise HTTPException(404, "User not found")
    user.role = role
    await db.commit()
    await db.refresh(user)
    return user

@router.delete("/{user_id}", status_code=204)
async def delete_user(
        user_id: int,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(require_role(UserRole.superuser)),
):
    result = await db.execute(select(User).where(User.id==user_id))
    user = result.scalar_one_or_none()

    if not user:
     raise HTTPException(404, "User not found")

    if user.id == current_user.id:
     raise HTTPException(400, "You cannot delete yourself")

    await db.delete(user)
    await db.commit()

