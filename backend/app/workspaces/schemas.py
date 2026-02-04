from pydantic import BaseModel


class CreateWorkspaceRequest(BaseModel):
    name: str


class WorkspaceOut(BaseModel):
    id: int
    name: str
    ownerId: int

    class Config:
        from_attributes = True


class AddWorkspaceMemberRequest(BaseModel):
    userId: int
    role: str = "member"
