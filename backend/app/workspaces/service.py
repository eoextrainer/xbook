from sqlalchemy.orm import Session
from . import models


def create_workspace(db: Session, owner_id: int, name: str) -> models.Workspace:
    workspace = models.Workspace(name=name, owner_id=owner_id)
    db.add(workspace)
    db.commit()
    db.refresh(workspace)
    member = models.WorkspaceMember(workspace_id=workspace.id, user_id=owner_id, role="admin")
    db.add(member)
    db.commit()
    return workspace


def list_user_workspaces(db: Session, user_id: int):
    return (
        db.query(models.Workspace)
        .join(models.WorkspaceMember, models.WorkspaceMember.workspace_id == models.Workspace.id)
        .filter(models.WorkspaceMember.user_id == user_id)
        .all()
    )


def add_member(db: Session, workspace_id: int, user_id: int, role: str):
    member = models.WorkspaceMember(workspace_id=workspace_id, user_id=user_id, role=role)
    db.add(member)
    db.commit()
    return member
