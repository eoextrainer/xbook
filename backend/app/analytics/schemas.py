from pydantic import BaseModel


class PageViewEvent(BaseModel):
    flipbookId: int
    pageIndex: int
    sessionId: str | None = None
    dwellMs: int | None = None


class ClickEvent(BaseModel):
    flipbookId: int
    pageIndex: int
    targetType: str | None = None
    targetId: str | None = None
    sessionId: str | None = None


class MediaEvent(BaseModel):
    flipbookId: int
    pageIndex: int
    mediaId: str
    eventType: str
    sessionId: str | None = None


class PerformanceMetric(BaseModel):
    flipbookId: int
    metricName: str
    metricValue: float
