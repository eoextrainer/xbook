from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from ....core.deps import get_db, get_current_user, require_active_subscription
from ....magazines import schemas, service

router = APIRouter(dependencies=[Depends(require_active_subscription)])


@router.post("", response_model=schemas.MagazineSummary, status_code=201)
def create_magazine(payload: schemas.CreateMagazineRequest, db: Session = Depends(get_db), user=Depends(get_current_user)):
    magazine = service.create_magazine(db, user.id, payload)
    return schemas.MagazineSummary(
        id=magazine.id,
        title=magazine.title,
        templateId=magazine.template_id,
        status=magazine.status,
    )


@router.get("", response_model=list[schemas.MagazineSummary])
def list_magazines(
    workspaceId: int | None = None,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    magazines = service.list_magazines(db, user.id, workspaceId)
    response = []
    seen = set()
    for m in magazines:
        title_key = (m.title or "").strip().lower()
        template_key = (m.template_id or "").strip().lower()
        dedupe_key = f"{title_key}::{template_key}"
        if dedupe_key in seen:
            continue
        seen.add(dedupe_key)
        flipbook = service.get_latest_flipbook(db, m.id)
        response.append(
            schemas.MagazineSummary(
                id=m.id,
                title=m.title,
                templateId=m.template_id,
                status=m.status,
                coverImageUrl=service.get_cover_from_manifest(flipbook.manifest if flipbook else {}),
                flipbookId=flipbook.id if flipbook else None,
            )
        )
    return response


@router.get("/{magazineId}", response_model=schemas.MagazineDetail)
def get_magazine(magazineId: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        magazine = service.get_magazine(db, user.id, magazineId)
    except ValueError:
        raise HTTPException(status_code=404, detail="Magazine not found")
    flipbook = service.get_latest_flipbook(db, magazine.id)
    return schemas.MagazineDetail(
        id=magazine.id,
        title=magazine.title,
        templateId=magazine.template_id,
        status=magazine.status,
        coverImageUrl=service.get_cover_from_manifest(flipbook.manifest if flipbook else {}),
        flipbookId=flipbook.id if flipbook else None,
        pages=[
            schemas.MagazinePageOut(
                pageIndex=p.page_index,
                templateId=p.template_id,
                fieldValues=p.field_values,
            )
            for p in sorted(magazine.pages, key=lambda page: page.page_index)
        ],
    )


@router.put("/{magazineId}/pages/{pageIndex}", response_model=schemas.MagazinePageOut)
def update_page(
    magazineId: int,
    pageIndex: int,
    payload: schemas.UpdatePageRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        page = service.update_page(db, user.id, magazineId, pageIndex, payload)
    except ValueError:
        raise HTTPException(status_code=404, detail="Page not found")
    return schemas.MagazinePageOut(
        pageIndex=page.page_index,
        templateId=page.template_id,
        fieldValues=page.field_values,
    )


@router.post("/{magazineId}/publish", response_model=schemas.PublishResponse, status_code=202)
def publish_magazine(magazineId: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        flipbook_id = service.publish_magazine(db, user.id, magazineId)
    except ValueError:
        raise HTTPException(status_code=404, detail="Magazine not found")
    return schemas.PublishResponse(status="processing", flipbookId=flipbook_id)


@router.post("/import-pdf", response_model=schemas.MagazineSummary, status_code=201)
async def import_pdf(
    pdf: UploadFile = File(...),
    title: str = Form(...),
    workspaceId: int | None = Form(None),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    if pdf.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="File must be a PDF")
    pdf_bytes = await pdf.read()
    if not pdf_bytes:
        raise HTTPException(status_code=400, detail="Empty PDF file")
    magazine = service.import_pdf(db, user.id, pdf, pdf_bytes, title, workspaceId)
    flipbook = service.get_latest_flipbook(db, magazine.id)
    return schemas.MagazineSummary(
        id=magazine.id,
        title=magazine.title,
        templateId=magazine.template_id,
        status=magazine.status,
        coverImageUrl=service.get_cover_from_manifest(flipbook.manifest if flipbook else {}),
        flipbookId=flipbook.id if flipbook else None,
    )


@router.delete("/{magazineId}", status_code=204)
def delete_magazine(magazineId: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        service.delete_magazine(db, user.id, magazineId)
    except ValueError:
        raise HTTPException(status_code=404, detail="Magazine not found")
    return
