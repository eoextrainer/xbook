from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ....core.deps import get_db
from ....flipbooks import service, schemas


router = APIRouter()


@router.get("/flipbooks", response_model=list[schemas.FlipbookSummary])
def list_kiosk_flipbooks(db: Session = Depends(get_db)):
    flipbooks = service.list_public_flipbooks(db)
    return [
        schemas.FlipbookSummary(
            id=fb.id,
            title=fb.title,
            magazineId=fb.magazine_id,
            coverImageUrl=(fb.manifest.get("pages", [{}])[0].get("imageUrl") if fb.manifest else None),
        )
        for fb in flipbooks
    ]


@router.get("/flipbooks/{flipbookId}", response_model=schemas.FlipbookManifest)
def get_kiosk_flipbook(flipbookId: int, db: Session = Depends(get_db)):
    try:
        manifest = service.get_public_flipbook_manifest(db, flipbookId)
    except ValueError:
        raise HTTPException(status_code=404, detail="Flipbook not found")
    return schemas.FlipbookManifest(**manifest)