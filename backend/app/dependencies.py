import uuid

from fastapi import Depends, Header, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User


def get_current_user(
    x_client_id: str | None = Header(default=None, alias="X-Client-ID"),
    db: Session = Depends(get_db),
) -> User:
    if x_client_id is None:
        raise HTTPException(status_code=422, detail="Missing X-Client-ID header")

    try:
        browser_id = str(uuid.UUID(x_client_id))
    except (ValueError, AttributeError, TypeError):
        raise HTTPException(status_code=422, detail="Invalid X-Client-ID") from None

    user = db.query(User).filter(User.browser_id == browser_id).first()
    if user is not None:
        return user

    user = User(browser_id=browser_id)
    db.add(user)
    try:
        db.commit()
        db.refresh(user)
        return user
    except IntegrityError:
        db.rollback()
        user = db.query(User).filter(User.browser_id == browser_id).one()
        return user
