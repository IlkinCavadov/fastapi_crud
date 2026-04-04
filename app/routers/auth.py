from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.auth.rate_limiter import InMemoryRateLimiter
from app.core.auth.tokens import create_access_token
from app.core.auth.hashing import hash_password, verify_password
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, UserResponse, TokenResponse

router = APIRouter(tags=["Auth"])
_rate_limiter = InMemoryRateLimiter()


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == payload.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed = hash_password(payload.password)
    user = User(
        **payload.model_dump(exclude={"password"}),
        password_hash=hashed
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@router.post("/login", response_model=TokenResponse)
async def login(payload: UserLogin, db: AsyncSession = Depends(get_db)):
    if _rate_limiter.is_locked(payload.email):
        raise HTTPException(429, "Too many failed attempts. Try again later.")

    result = await db.execute(select(User).where(User.email == payload.email))
    user = result.scalar_one_or_none()

    if not user:
        _rate_limiter.record_failure(payload.email)
        raise HTTPException(401, "Invalid email or password")

    if not verify_password(user.password_hash, payload.password):
        _rate_limiter.record_failure(payload.email)
        raise HTTPException(401, "Invalid email or password")

    _rate_limiter.record_success(payload.email)
    token, expires_at = create_access_token(user.id)
    return TokenResponse(access_token=token, token_type="bearer")