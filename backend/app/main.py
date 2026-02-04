from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core.config import settings
from .core.database import Base, engine, SessionLocal
from .core.security import get_password_hash
from .api.v1.router import api_router
from .accounts import models as _accounts_models
from .magazines import models as _magazines_models
from .flipbooks import models as _flipbooks_models
from .assets import models as _assets_models
from .analytics import models as _analytics_models
from .subscriptions import models as _subscriptions_models
from .magazines import service as magazines_service
import threading
from .workspaces import models as _workspaces_models
from pathlib import Path


Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.PROJECT_NAME)

allow_origins = ["*"] if settings.FRONTEND_ORIGIN == "*" else [settings.FRONTEND_ORIGIN]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(api_router, prefix=settings.API_V1_STR)


@app.on_event("startup")
def seed_demo_user():
    def _seed():
        db = SessionLocal()
        try:
            demo_email = "demo@eoex.pub"
            demo_user = db.query(_accounts_models.User).filter(_accounts_models.User.email == demo_email).first()
            if not demo_user:
                demo_user = _accounts_models.User(
                    email=demo_email,
                    hashed_password=get_password_hash("secret"),
                    role="publisher",
                )
                db.add(demo_user)
                db.commit()
                db.refresh(demo_user)

            plan = db.query(_subscriptions_models.Plan).filter(_subscriptions_models.Plan.code == "standard").first()
            if not plan:
                plan = _subscriptions_models.Plan(
                    name="Standard",
                    code="standard",
                    price_cents=1999,
                    currency="EUR",
                    interval="month",
                )
                db.add(plan)
                db.commit()
                db.refresh(plan)

            subscription = (
                db.query(_subscriptions_models.Subscription)
                .filter(_subscriptions_models.Subscription.user_id == demo_user.id)
                .order_by(_subscriptions_models.Subscription.id.desc())
                .first()
            )
            if not subscription or subscription.status != "active":
                subscription = _subscriptions_models.Subscription(
                    user_id=demo_user.id,
                    plan_id=plan.id,
                    status="active",
                )
                db.add(subscription)
                db.commit()

            if settings.MAGZ_SEED_ON_STARTUP:
                candidate_roots = [
                    settings.MAGZ_ROOT,
                    "/home/sos10/Documents/XBOOX/base/magz",
                    "/home/sos10/Documents/XBOOX/magz",
                ]
                seen = set()
                for root in candidate_roots:
                    if not root or root in seen:
                        continue
                    seen.add(root)
                    if Path(root).exists():
                        magazines_service.seed_magz_from_folder(db, demo_user.id, root)
        finally:
            db.close()

    threading.Thread(target=_seed, daemon=True).start()
