from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from ....core.config import settings

router = APIRouter()


@router.get("/{file_path:path}")
def get_media_file(file_path: str):
    media_root = Path(settings.MEDIA_ROOT).resolve()
    target = (media_root / file_path).resolve()
    if not str(target).startswith(str(media_root)) or not target.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(str(target))
