from pydantic import BaseModel
from typing import Any, List


class FieldValue(BaseModel):
    fieldId: str
    kind: str
    value: str


class MagazinePageOut(BaseModel):
    pageIndex: int
    templateId: str
    fieldValues: List[FieldValue]


class MagazineSummary(BaseModel):
    id: int
    title: str
    templateId: str
    status: str
    flipbookId: int | None = None
    coverImageUrl: str | None = None
    coverImageUrl: str | None = None
    flipbookId: int | None = None

    class Config:
        from_attributes = True


class MagazineDetail(MagazineSummary):
    pages: List[MagazinePageOut]


class CreateMagazineRequest(BaseModel):
    templateId: str
    title: str
    workspaceId: int | None = None
    description: str | None = None


class UpdatePageRequest(BaseModel):
    fieldValues: List[FieldValue]


class PublishResponse(BaseModel):
    status: str
    flipbookId: int | None = None


class FlipbookManifest(BaseModel):
    id: str
    title: str
    pages: list[Any]
    settings: dict[str, Any]
