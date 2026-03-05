from pydantic import BaseModel, ConfigDict

class ItemCreate(BaseModel):
    title: str
    description: str | None = None
    is_active: bool = True

class ItemUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    is_active: bool | None = None

class ItemResponse(ItemCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int