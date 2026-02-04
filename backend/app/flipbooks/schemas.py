from datetime import datetime
from pydantic import BaseModel
from typing import Any


class FlipbookSummary(BaseModel):
    id: int
    title: str
    magazineId: int | None
    coverImageUrl: str | None = None
    description: str | None = None
    category: str | None = None
    pageCount: int | None = None
    createdAt: datetime | None = None

    class Config:
        from_attributes = True


class FlipbookManifest(BaseModel):
    id: str
    title: str
    pages: list[Any]
    settings: dict[str, Any]
