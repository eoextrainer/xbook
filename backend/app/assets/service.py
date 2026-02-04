from pathlib import Path
from fastapi import UploadFile
from sqlalchemy.orm import Session
from ..core.config import settings
from . import models


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


async def handle_upload(db: Session, file: UploadFile, asset_type: str, owner_id: int) -> models.Asset:
    media_root = Path(settings.MEDIA_ROOT)
    assets_dir = media_root / "assets"
    ensure_dir(assets_dir)

    file_suffix = Path(file.filename or "upload").suffix
    storage_name = f"{owner_id}-{file.filename}"
    storage_path = assets_dir / storage_name

    with storage_path.open("wb") as buffer:
        buffer.write(await file.read())

    asset = models.Asset(
        owner_id=owner_id,
        type=asset_type,
        storage_url=str(storage_path),
        mime_type=file.content_type,
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset


def resolve_asset_url(value: str) -> str:
    if value.startswith("asset:"):
        asset_id = int(value.split(":", 1)[1])
        return f"/api/v1/assets/{asset_id}/file"
    return value
