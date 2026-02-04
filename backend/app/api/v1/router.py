from fastapi import APIRouter
from .endpoints import auth, assets, magazines, flipbooks, analytics, subscriptions, workspaces, media, kiosk

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(assets.router, prefix="/assets", tags=["assets"])
api_router.include_router(magazines.router, prefix="/magazines", tags=["magazines"])
api_router.include_router(flipbooks.router, prefix="/flipbooks", tags=["flipbooks"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(subscriptions.router, prefix="/subscriptions", tags=["subscriptions"])
api_router.include_router(workspaces.router, prefix="/workspaces", tags=["workspaces"])
api_router.include_router(media.router, prefix="/media", tags=["media"])
api_router.include_router(kiosk.router, prefix="/kiosk", tags=["kiosk"])
