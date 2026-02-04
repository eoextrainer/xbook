from fastapi import APIRouter, Depends, File, UploadFile, Form, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from ....core.deps import get_db, get_current_user
from ....assets import service as asset_service
from ....assets import models

router = APIRouter()


@router.post("/upload")
async def upload_asset(
    file: UploadFile = File(...),
    type: str = Form(...),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    asset = await asset_service.handle_upload(db, file, type, user.id)
    return {"assetId": asset.id, "url": asset.storage_url, "type": asset.type}


@router.get("/{asset_id}/file")
def get_asset_file(asset_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    return FileResponse(asset.storage_url)
