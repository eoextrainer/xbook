from sqlalchemy.orm import Session
from . import models


def list_flipbooks(db: Session, owner_id: int, workspace_id: int | None = None):
    query = db.query(models.Flipbook).filter(models.Flipbook.owner_id == owner_id)
    return query.order_by(models.Flipbook.id.desc()).all()


def get_flipbook_manifest(db: Session, owner_id: int, flipbook_id: int):
    flipbook = (
        db.query(models.Flipbook)
        .filter(models.Flipbook.owner_id == owner_id, models.Flipbook.id == flipbook_id)
        .first()
    )
    if not flipbook:
        raise ValueError("Flipbook not found")
    return flipbook.manifest


def list_public_flipbooks(db: Session):
    return db.query(models.Flipbook).order_by(models.Flipbook.id.desc()).all()


def get_public_flipbook_manifest(db: Session, flipbook_id: int):
    flipbook = db.query(models.Flipbook).filter(models.Flipbook.id == flipbook_id).first()
    if not flipbook:
        raise ValueError("Flipbook not found")
    return flipbook.manifest
