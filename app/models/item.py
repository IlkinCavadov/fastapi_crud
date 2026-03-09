from __future__ import annotations
from typing import TYPE_CHECKING
from datetime import datetime, timezone
import enum




from sqlalchemy import String, Boolean, Column, Enum as SAEnum, DateTime, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
if TYPE_CHECKING:
    from app.models.user import User # only imported for type hints, not at runtime


class Item(Base):
    __tablename__ = 'items'
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None]
    priority: Mapped[str] = mapped_column(SAEnum("low", "medium", "high", name="priority_enum"), default="low")
    status: Mapped[str] = mapped_column(SAEnum("active", "in_progress", "done", name="status_enum"), default="active")
    due_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True),nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)

    owner: Mapped["User"] = relationship("User", back_populates="items")

