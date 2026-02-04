from sqlalchemy.orm import Session
from . import models
from . import schemas


def record_page_view(db: Session, event: schemas.PageViewEvent):
    item = models.PageView(
        flipbook_id=event.flipbookId,
        page_index=event.pageIndex,
        session_id=event.sessionId,
        dwell_ms=event.dwellMs,
    )
    db.add(item)
    db.commit()


def record_click(db: Session, event: schemas.ClickEvent):
    item = models.ClickEvent(
        flipbook_id=event.flipbookId,
        page_index=event.pageIndex,
        target_type=event.targetType,
        target_id=event.targetId,
        session_id=event.sessionId,
    )
    db.add(item)
    db.commit()


def record_media(db: Session, event: schemas.MediaEvent):
    item = models.MediaEvent(
        flipbook_id=event.flipbookId,
        page_index=event.pageIndex,
        media_id=event.mediaId,
        event_type=event.eventType,
        session_id=event.sessionId,
    )
    db.add(item)
    db.commit()


def record_performance(db: Session, event: schemas.PerformanceMetric):
    item = models.PerformanceMetric(
        flipbook_id=event.flipbookId,
        metric_name=event.metricName,
        metric_value=event.metricValue,
    )
    db.add(item)
    db.commit()
