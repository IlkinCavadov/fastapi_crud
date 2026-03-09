from __future__ import annotations
from typing import TYPE_CHECKING
from datetime import datetime
import enum
from sqlalchemy import String, Boolean, Column, Enum as SAEnum, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
if TYPE_CHECKING:
    from app.models.item import Item # only imported for type hints, not at runtime

class UserRole(str, enum.Enum):
    user = 'user' #can only manage own tasks
    admin = 'manager' #manage and see team tasks
    superuser = 'superuser' #full access

class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True)
    firstname: Mapped[str] = mapped_column(String(255))
    lastname: Mapped[str] = mapped_column(String(255))
    username: Mapped[str] = mapped_column(String(255))
    email: Mapped[str] = mapped_column(String(255))
    password_hash: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(default=True)
    role: Mapped[UserRole] = mapped_column(SAEnum(UserRole), default=UserRole.user)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    items: Mapped[list["item"]] = relationship("Item", back_populates="owner")