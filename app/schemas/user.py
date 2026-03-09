from datetime import datetime
from pydantic import BaseModel, ConfigDict
from app.models.user import UserRole


class UserBase(BaseModel):
    firstname: str
    lastname: str
    username: str
    email: str


class UserCreate(UserBase):
    password: str
    role: UserRole = UserRole.user      # ✅ fixed


class UserLogin(BaseModel):
    email: str
    password: str


class UserUpdate(BaseModel):
    firstname: str | None = None
    lastname: str | None = None
    username: str | None = None
    email: str | None = None
    password: str | None = None
    is_active: bool | None = None
    role: UserRole | None = None        # ✅ optional for admin to change


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    role: UserRole = UserRole.user      # ✅ fixed
    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):        # ✅ fixed — no inheritance
    access_token: str
    token_type: str = "bearer"