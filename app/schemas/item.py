from datetime import datetime
from pydantic import BaseModel, ConfigDict



class ItemBase(BaseModel):
    title: str
    description: str | None = None
    priority: str | None = "low"
    status: str | None = "active"
    due_date: datetime | None = None
    is_active: bool = True



class ItemCreate(ItemBase):
    user_id: int | None = None


class ItemUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    priority: str | None = None
    status: str | None = None
    due_date: datetime | None = None
    is_active: bool | None = None


class ItemResponse(ItemBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    created_at: datetime   # ← only here, database sets this
