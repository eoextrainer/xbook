from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ....core.deps import get_db
from ....flipbooks import service, schemas


router = APIRouter()


def infer_category(title: str | None, description: str | None) -> str | None:
    text = f"{title or ''} {description or ''}".lower()
    if any(word in text for word in ["sustainability", "eco", "green", "climate"]):
        return "Sustainability"
    if any(word in text for word in ["design", "interior", "architecture", "studio"]):
        return "Design"
    if any(word in text for word in ["fashion", "style", "runway", "couture"]):
        return "Fashion"
    if any(word in text for word in ["art", "gallery", "museum", "illustration"]):
        return "Art"
    if any(word in text for word in ["business", "enterprise", "startup", "strategy"]):
        return "Business"
    if any(word in text for word in ["travel", "journey", "destination", "adventure"]):
        return "Travel"
    if any(word in text for word in ["food", "cuisine", "chef", "recipe"]):
        return "Food"
    if any(word in text for word in ["tech", "technology", "innovation", "ai", "digital"]):
        return "Technology"
    return None


@router.get("/flipbooks", response_model=list[schemas.FlipbookSummary])
def list_kiosk_flipbooks(
    db: Session = Depends(get_db),
    q: str | None = Query(default=None),
    category: str | None = Query(default=None),
):
    flipbooks = service.list_public_flipbooks(db)
    items: list[schemas.FlipbookSummary] = []
    query_text = (q or "").strip().lower()
    category_text = (category or "").strip().lower()
    seen = set()

    for fb in flipbooks:
        description = fb.description
        inferred_category = infer_category(fb.title, description)
        if query_text and query_text not in (fb.title or "").lower() and query_text not in (description or "").lower():
            continue
        if category_text and (inferred_category or "").lower() != category_text:
            continue
        title_key = (fb.title or "").strip().lower()
        if title_key in seen:
            continue
        seen.add(title_key)
        page_count = len(fb.manifest.get("pages", [])) if fb.manifest else None
        items.append(
            schemas.FlipbookSummary(
                id=fb.id,
                title=fb.title,
                magazineId=fb.magazine_id,
                coverImageUrl=(fb.manifest.get("pages", [{}])[0].get("imageUrl") if fb.manifest else None),
                description=description,
                category=inferred_category,
                pageCount=page_count,
                createdAt=fb.created_at,
            )
        )
    return items


@router.get("/categories", response_model=list[str])
def list_kiosk_categories(db: Session = Depends(get_db)):
    flipbooks = service.list_public_flipbooks(db)
    categories = {
        infer_category(fb.title, fb.description)
        for fb in flipbooks
        if infer_category(fb.title, fb.description)
    }
    return sorted(categories)


@router.get("/flipbooks/{flipbookId}", response_model=schemas.FlipbookManifest)
def get_kiosk_flipbook(flipbookId: int, db: Session = Depends(get_db)):
    try:
        manifest = service.get_public_flipbook_manifest(db, flipbookId)
    except ValueError:
        raise HTTPException(status_code=404, detail="Flipbook not found")
    return schemas.FlipbookManifest(**manifest)