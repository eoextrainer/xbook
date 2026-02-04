from pathlib import Path
import re
from PIL import Image
from fastapi import UploadFile
from sqlalchemy.orm import Session
from ..core.config import settings
from ..flipbooks import models as flipbook_models
from .rendering import render_template_page, build_media_regions
from . import models, schemas
from .processing import render_pdf_to_images, create_placeholder_manifest
from .templates import FLAGSHIP_TEMPLATE_ID, FLAGSHIP_PAGES


def create_magazine(db: Session, owner_id: int, payload: schemas.CreateMagazineRequest) -> models.Magazine:
    magazine = models.Magazine(
        owner_id=owner_id,
        workspace_id=payload.workspaceId,
        template_id=payload.templateId,
        title=payload.title,
        description=payload.description,
        status="draft",
    )
    db.add(magazine)
    db.commit()
    db.refresh(magazine)

    if payload.templateId == FLAGSHIP_TEMPLATE_ID:
        for idx, template_id in enumerate(FLAGSHIP_PAGES):
            page = models.MagazinePage(
                magazine_id=magazine.id,
                template_id=template_id,
                page_index=idx,
                field_values=[],
            )
            db.add(page)
        db.commit()

    return magazine


def list_magazines(db: Session, owner_id: int, workspace_id: int | None = None):
    query = db.query(models.Magazine).filter(models.Magazine.owner_id == owner_id)
    if workspace_id is not None:
        query = query.filter(models.Magazine.workspace_id == workspace_id)
    return query.order_by(models.Magazine.id.desc()).all()


def get_latest_flipbook(db: Session, magazine_id: int):
    return (
        db.query(flipbook_models.Flipbook)
        .filter(flipbook_models.Flipbook.magazine_id == magazine_id)
        .order_by(flipbook_models.Flipbook.id.desc())
        .first()
    )


def get_cover_from_manifest(manifest: dict) -> str | None:
    pages = manifest.get("pages") if isinstance(manifest, dict) else None
    if not pages:
        return None
    first = pages[0]
    return first.get("imageUrl") if isinstance(first, dict) else None


def get_magazine(db: Session, owner_id: int, magazine_id: int) -> models.Magazine:
    magazine = (
        db.query(models.Magazine)
        .filter(models.Magazine.owner_id == owner_id, models.Magazine.id == magazine_id)
        .first()
    )
    if not magazine:
        raise ValueError("Magazine not found")
    return magazine


def update_page(
    db: Session, owner_id: int, magazine_id: int, page_index: int, payload: schemas.UpdatePageRequest
) -> models.MagazinePage:
    magazine = get_magazine(db, owner_id, magazine_id)
    page = (
        db.query(models.MagazinePage)
        .filter(models.MagazinePage.magazine_id == magazine.id, models.MagazinePage.page_index == page_index)
        .first()
    )
    if not page:
        raise ValueError("Page not found")
    page.field_values = [fv.model_dump() for fv in payload.fieldValues]
    db.commit()
    db.refresh(page)
    return page


def _import_pdf_bytes(
    db: Session,
    owner_id: int,
    pdf_bytes: bytes,
    title: str,
    workspace_id: int | None,
    template_id: str = "pdf-import",
    description: str | None = None,
) -> models.Magazine:
    magazine = models.Magazine(
        owner_id=owner_id,
        workspace_id=workspace_id,
        template_id=template_id,
        title=title,
        description=description,
        status="processing",
    )
    db.add(magazine)
    db.commit()
    db.refresh(magazine)

    pdf_dir = Path(settings.MEDIA_ROOT) / "pdf" / f"mag-{magazine.id}"
    pdf_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = pdf_dir / "source.pdf"
    with pdf_path.open("wb") as buffer:
        buffer.write(pdf_bytes)

    pages_dir = Path(settings.MEDIA_ROOT) / "pages" / f"mag-{magazine.id}"
    pages = render_pdf_to_images(str(pdf_path), pages_dir)
    manifest = create_placeholder_manifest(title)
    manifest["id"] = f"mag-{magazine.id}"
    manifest["pages"] = pages

    flipbook = flipbook_models.Flipbook(
        owner_id=owner_id,
        magazine_id=magazine.id,
        title=magazine.title,
        description=magazine.description,
        pdf_path=str(pdf_path),
        manifest=manifest,
    )
    db.add(flipbook)
    magazine.status = "ready"
    db.commit()
    return magazine


def import_pdf(
    db: Session,
    owner_id: int,
    pdf: UploadFile,
    pdf_bytes: bytes,
    title: str,
    workspace_id: int | None,
) -> models.Magazine:
    return _import_pdf_bytes(db, owner_id, pdf_bytes, title, workspace_id, template_id="pdf-import")


def delete_magazine(db: Session, owner_id: int, magazine_id: int) -> None:
    magazine = get_magazine(db, owner_id, magazine_id)
    db.query(flipbook_models.Flipbook).filter(flipbook_models.Flipbook.magazine_id == magazine.id).delete()
    db.delete(magazine)
    db.commit()




def import_pdf_from_path(db: Session, owner_id: int, title: str, pdf_path: Path) -> models.Magazine:
    with pdf_path.open("rb") as handle:
        pdf_bytes = handle.read()
    return _import_pdf_bytes(
        db,
        owner_id,
        pdf_bytes,
        title,
        workspace_id=None,
        template_id="pdf-seed",
        description="Seeded from magz folder",
    )


def _title_from_filename(filename: str) -> str:
    title = Path(filename).stem.replace("_", " ").replace("-", " ")
    title = re.sub(r"\s+", " ", title).strip()
    return title.title() if title else "Untitled Magazine"


def seed_magz_from_folder(db: Session, owner_id: int, magz_root: str) -> int:
    folder = Path(magz_root)
    if not folder.exists() or not folder.is_dir():
        return 0

    created = 0
    pdf_files = sorted(folder.glob("*.pdf"))
    for pdf_path in pdf_files:
        existing = (
            db.query(flipbook_models.Flipbook)
            .filter(flipbook_models.Flipbook.pdf_path == str(pdf_path))
            .first()
        )
        if existing:
            continue

        title = _title_from_filename(pdf_path.name)
        duplicate_title = (
            db.query(flipbook_models.Flipbook)
            .filter(flipbook_models.Flipbook.title.ilike(title))
            .first()
        )
        if duplicate_title:
            continue
        magazine = import_pdf_from_path(db, owner_id, title, pdf_path)
        latest_flipbook = get_latest_flipbook(db, magazine.id)
        if latest_flipbook:
            latest_flipbook.pdf_path = str(pdf_path)
            db.add(latest_flipbook)
            db.commit()

        created += 1

    return created
def publish_magazine(db: Session, owner_id: int, magazine_id: int) -> int:
    magazine = get_magazine(db, owner_id, magazine_id)
    pdf_dir = Path(settings.MEDIA_ROOT) / "pdf" / f"mag-{magazine.id}"
    pdf_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = pdf_dir / "magazine.pdf"

    # Placeholder PDF to keep file references stable
    pdf_path.write_bytes(b"%PDF-1.4\n%EOEX placeholder\n")

    pages_dir = Path(settings.MEDIA_ROOT) / "pages" / f"mag-{magazine.id}"
    pages_dir.mkdir(parents=True, exist_ok=True)

    pages = []
    sorted_pages = sorted(magazine.pages, key=lambda page: page.page_index)
    page_count = max(len(sorted_pages), 1)

    for idx in range(page_count):
        page = sorted_pages[idx] if idx < len(sorted_pages) else None
        template_id = page.template_id if page else "page"
        field_values = page.field_values if page else []

        image = render_template_page(db, template_id, magazine.title or "EOEX Flagship", field_values)

        image_path = pages_dir / f"page-{idx + 1}.jpg"
        image.save(image_path, "JPEG", quality=85)

        relative_path = image_path.relative_to(Path(settings.MEDIA_ROOT))
        pages.append(
            {
                "index": idx,
                "imageUrl": f"/api/v1/media/{relative_path.as_posix()}",
                "width": 1200,
                "height": 1600,
                "mediaRegions": build_media_regions(template_id, field_values),
            }
        )

    manifest = create_placeholder_manifest(magazine.title)
    manifest["id"] = f"mag-{magazine.id}"
    manifest["pages"] = pages

    flipbook = flipbook_models.Flipbook(
        owner_id=owner_id,
        magazine_id=magazine.id,
        title=magazine.title,
        description=magazine.description,
        pdf_path=str(pdf_path),
        manifest=manifest,
    )
    db.add(flipbook)
    magazine.status = "ready"
    db.commit()
    db.refresh(flipbook)
    return flipbook.id


def delete_magazine(db: Session, owner_id: int, magazine_id: int) -> None:
    magazine = get_magazine(db, owner_id, magazine_id)
    db.query(flipbook_models.Flipbook).filter(flipbook_models.Flipbook.magazine_id == magazine.id).delete()
    db.delete(magazine)
    db.commit()
