# app/routers/auth.py


from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.auth import rate_limiter
from app.core.auth.rate_limiter import InMemoryRateLimiter
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, UserResponse, TokenResponse
from app.core.auth.hashing import hash_password, verify_password
from app.core.auth.tokens import create_access_token, RefreshTokenStore

router = APIRouter(prefix="/auth", tags=["Auth"])
_rate_limiter = InMemoryRateLimiter()
_refresh_store = RefreshTokenStore()


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    # 1. check if email already exists
    result = await db.execute(select(User).where(User.email == payload.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

    # 2. hash the password
    hashed = hash_password(payload.password)

    # 3. create user — exclude plain password, set hash instead
    user = User(
        **payload.model_dump(exclude={"password"}),
        password_hash=hashed
    )

    # 4. save and return
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user




@router.post("/login", response_model=TokenResponse)
async def login(payload: UserLogin, db: AsyncSession = Depends(get_db)):

    if _rate_limiter.is_locked(payload.email):
        raise HTTPException(429, "Too many failed attempts. Try again later.")

    result = await db.execute(select(User).where(User.email==payload.email))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(401, "Invalid User or password")
    if not verify_password(user.password_hash, payload.password):
        _rate_limiter.record_failure(user.email)
        raise HTTPException(status_code=401, detail="Invalid User Email or password")
    _rate_limiter.record_success(user.email)
    token, expires_at = create_access_token(user.id)
    return TokenResponse(access_token=token, token_type="bearer")





    # 1. find user by email
    # 2. verify password
    # 3. create token
    # 4. return token
