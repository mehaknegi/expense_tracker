from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Category, Expense, User
from app.schemas import ExpenseCreate


def create_expense(db: Session, user: User, data: ExpenseCreate) -> Expense:
    category = db.scalar(select(Category).where(Category.id == data.category_id))
    if category is None:
        raise HTTPException(status_code=422, detail="Unknown category_id")

    expense = Expense(
        user_id=user.id,
        category_id=category.id,
        amount_paise=int(data.amount * 100),
        spent_on=data.spent_on,
        note=data.note,
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense
