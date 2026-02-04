from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ....core.deps import get_db
from ....analytics import schemas, service

router = APIRouter()


@router.post("/page-view", status_code=202)
def page_view(event: schemas.PageViewEvent, db: Session = Depends(get_db)):
    service.record_page_view(db, event)
    return {}


@router.post("/click", status_code=202)
def click(event: schemas.ClickEvent, db: Session = Depends(get_db)):
    service.record_click(db, event)
    return {}


@router.post("/media", status_code=202)
def media(event: schemas.MediaEvent, db: Session = Depends(get_db)):
    service.record_media(db, event)
    return {}


@router.post("/performance", status_code=202)
def performance(event: schemas.PerformanceMetric, db: Session = Depends(get_db)):
    service.record_performance(db, event)
    return {}
