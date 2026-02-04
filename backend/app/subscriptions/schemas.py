from pydantic import BaseModel


class PlanOut(BaseModel):
    id: int
    name: str
    code: str
    priceCents: int
    currency: str
    interval: str

    class Config:
        from_attributes = True


class CreateSubscriptionRequest(BaseModel):
    planId: int
    paymentMethodId: str


class SubscriptionOut(BaseModel):
    id: int
    planId: int
    status: str
    startedAt: str | None = None
    currentPeriodEnd: str | None = None

    class Config:
        from_attributes = True
