from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ....core.deps import get_db, get_current_user, require_active_subscription
from ....flipbooks import service, schemas

router = APIRouter(dependencies=[Depends(require_active_subscription)])


@router.get("", response_model=list[schemas.FlipbookSummary])
def list_flipbooks(db: Session = Depends(get_db), user=Depends(get_current_user)):
    flipbooks = service.list_flipbooks(db, user.id)
    return [
        schemas.FlipbookSummary(
            id=fb.id,
            title=fb.title,
            magazineId=fb.magazine_id,
            coverImageUrl=(fb.manifest.get("pages", [{}])[0].get("imageUrl") if fb.manifest else None),
            description=fb.description,
            pageCount=len(fb.manifest.get("pages", [])) if fb.manifest else None,
            createdAt=fb.created_at,
        )
        for fb in flipbooks
    ]


@router.get("/{flipbookId}", response_model=schemas.FlipbookManifest)
def get_flipbook(flipbookId: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        manifest = service.get_flipbook_manifest(db, user.id, flipbookId)
    except ValueError:
        raise HTTPException(status_code=404, detail="Flipbook not found")
    return schemas.FlipbookManifest(**manifest)
