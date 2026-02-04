from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ....core.deps import get_db, get_current_user
from ....workspaces import schemas, service
from ....magazines import service as magazine_service, schemas as magazine_schemas

router = APIRouter()


@router.post("", response_model=schemas.WorkspaceOut, status_code=201)
def create_workspace(payload: schemas.CreateWorkspaceRequest, db: Session = Depends(get_db), user=Depends(get_current_user)):
    workspace = service.create_workspace(db, user.id, payload.name)
    return schemas.WorkspaceOut(id=workspace.id, name=workspace.name, ownerId=workspace.owner_id)


@router.get("", response_model=list[schemas.WorkspaceOut])
def list_workspaces(db: Session = Depends(get_db), user=Depends(get_current_user)):
    workspaces = service.list_user_workspaces(db, user.id)
    return [schemas.WorkspaceOut(id=w.id, name=w.name, ownerId=w.owner_id) for w in workspaces]


@router.post("/{workspaceId}/members", status_code=201)
def add_member(
    workspaceId: int,
    payload: schemas.AddWorkspaceMemberRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    service.add_member(db, workspaceId, payload.userId, payload.role)
    return {}


@router.get("/{workspaceId}/magazines", response_model=list[magazine_schemas.MagazineSummary])
def list_workspace_magazines(workspaceId: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    magazines = magazine_service.list_magazines(db, user.id, workspaceId)
    return [
        magazine_schemas.MagazineSummary(
            id=m.id,
            title=m.title,
            templateId=m.template_id,
            status=m.status,
        )
        for m in magazines
    ]
