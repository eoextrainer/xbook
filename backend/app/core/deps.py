from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from .config import settings
from .database import SessionLocal
from ..accounts import models as account_models
from ..subscriptions import models as subscription_models

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        subject: str | None = payload.get("sub")
        if subject is None:
            raise credentials_exception
    except JWTError as exc:
        raise credentials_exception from exc
    user = db.query(account_models.User).filter(account_models.User.email == subject).first()
    if user is None:
        raise credentials_exception
    return user


def require_active_subscription(
    db: Session = Depends(get_db),
    user: account_models.User = Depends(get_current_user),
):
    subscription = (
        db.query(subscription_models.Subscription)
        .filter(subscription_models.Subscription.user_id == user.id)
        .order_by(subscription_models.Subscription.id.desc())
        .first()
    )
    if not subscription or subscription.status != "active":
        raise HTTPException(status_code=402, detail="Subscription inactive")
    return user
