from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ....core.deps import get_db, get_current_user
from ....subscriptions import schemas, service

router = APIRouter()


@router.get("/plans", response_model=list[schemas.PlanOut])
def list_plans(db: Session = Depends(get_db)):
    plans = service.list_plans(db)
    return [
        schemas.PlanOut(
            id=p.id,
            name=p.name,
            code=p.code,
            priceCents=p.price_cents,
            currency=p.currency,
            interval=p.interval,
        )
        for p in plans
    ]


@router.post("", response_model=schemas.SubscriptionOut, status_code=201)
def create_subscription(
    payload: schemas.CreateSubscriptionRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    subscription = service.create_subscription(db, user.id, payload.planId)
    return schemas.SubscriptionOut(
        id=subscription.id,
        planId=subscription.plan_id,
        status=subscription.status,
        startedAt=str(subscription.started_at) if subscription.started_at else None,
        currentPeriodEnd=str(subscription.current_period_end) if subscription.current_period_end else None,
    )


@router.get("/me", response_model=schemas.SubscriptionOut | None)
def get_subscription(db: Session = Depends(get_db), user=Depends(get_current_user)):
    subscription = service.get_user_subscription(db, user.id)
    if not subscription:
        return None
    return schemas.SubscriptionOut(
        id=subscription.id,
        planId=subscription.plan_id,
        status=subscription.status,
        startedAt=str(subscription.started_at) if subscription.started_at else None,
        currentPeriodEnd=str(subscription.current_period_end) if subscription.current_period_end else None,
    )


@router.delete("/me", status_code=204)
def cancel_subscription(db: Session = Depends(get_db), user=Depends(get_current_user)):
    service.cancel_user_subscription(db, user.id)
    return
