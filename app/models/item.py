from datetime import datetime, timezone
import enum

from sqlalchemy import String, Boolean, Column, Enum as SAEnum, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base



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

