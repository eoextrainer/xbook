from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from . import models


def ensure_default_plans(db: Session):
    if db.query(models.Plan).count() == 0:
        plan = models.Plan(name="Standard", code="standard", price_cents=1999, currency="EUR", interval="month")
        db.add(plan)
        db.commit()


def list_plans(db: Session):
    ensure_default_plans(db)
    return db.query(models.Plan).filter(models.Plan.is_active == True).all()


def create_subscription(db: Session, user_id: int, plan_id: int):
    plan = db.query(models.Plan).filter(models.Plan.id == plan_id).first()
    if not plan:
        raise ValueError("Plan not found")
    subscription = models.Subscription(
        user_id=user_id,
        plan_id=plan.id,
        status="active",
        current_period_end=datetime.now(timezone.utc) + timedelta(days=30),
    )
    db.add(subscription)
    db.commit()
    db.refresh(subscription)
    return subscription


def get_user_subscription(db: Session, user_id: int):
    return (
        db.query(models.Subscription)
        .filter(models.Subscription.user_id == user_id)
        .order_by(models.Subscription.id.desc())
        .first()
    )


def cancel_user_subscription(db: Session, user_id: int):
    subscription = get_user_subscription(db, user_id)
    if not subscription:
        return None
    subscription.status = "canceled"
    subscription.canceled_at = datetime.now(timezone.utc)
    db.commit()
    return subscription
