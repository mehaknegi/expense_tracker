from datetime import datetime, timezone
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
def get_owned_expense(db: Session, user: User, expense_id: int, include_deleted: bool = False) -> Expense:
    query = select(Expense).where(Expense.id == expense_id, Expense.user_id == user.id)
    if not include_deleted:
        query = query.where(Expense.deleted_at.is_(None))
    expense = db.scalar(query)
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


def update_expense(db: Session, user: User, expense_id: int, data: ExpenseCreate) -> Expense:
    expense = get_owned_expense(db, user, expense_id)
    if db.get(Category, data.category_id) is None:
        raise HTTPException(status_code=422, detail="Unknown category_id")
    expense.category_id = data.category_id
    expense.amount_paise = int(data.amount * 100)
    expense.spent_on = data.spent_on
    expense.note = data.note
    db.commit()
    return expense


def delete_expense(db: Session, user: User, expense_id: int) -> None:
    get_owned_expense(db, user, expense_id).deleted_at = datetime.now(timezone.utc)
    db.commit()


def restore_expense(db: Session, user: User, expense_id: int) -> Expense:
    expense = get_owned_expense(db, user, expense_id, include_deleted=True)
    expense.deleted_at = None
    db.commit()
    return expense