import os
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import Base, SessionLocal, engine, get_db
from app.dependencies import get_current_user
from app.models import Category, Expense, User
from app.schemas import ExpenseCreate
from app.services import create_expense, delete_expense, restore_expense, update_expense


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        for name in ("Food", "Travel", "Bills", "Shopping", "Other"):
            if db.scalar(select(Category).where(Category.name == name)) is None:
                db.add(Category(name=name))
        db.commit()
    yield


allowed_origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")
    if origin.strip()
]

app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/categories")
def list_categories(db: Session = Depends(get_db)):
    categories = db.scalars(select(Category).order_by(Category.id)).all()
    return [{"id": category.id, "name": category.name} for category in categories]


@app.post("/expenses", status_code=201)
def add_expense(
    data: ExpenseCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    expense = create_expense(db, user, data)
    return {
        "id": expense.id,
        "amount_paise": expense.amount_paise,
        "category_id": expense.category_id,
        "spent_on": expense.spent_on,
        "note": expense.note,
    }


@app.get("/expenses")
def list_expenses(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    rows = db.execute(
        select(Expense, Category.name)
        .join(Category, Category.id == Expense.category_id)
        .where(Expense.user_id == user.id, Expense.deleted_at.is_(None))
        .order_by(Expense.spent_on.desc(), Expense.created_at.desc())
    ).all()

    return [
        {
            "id": expense.id,
            "amount_paise": expense.amount_paise,
            "category_id": expense.category_id,
            "category_name": category_name,
            "spent_on": expense.spent_on,
            "note": expense.note,
        }
        for expense, category_name in rows
    ]
def expense_response(expense):
    return {
        "id": expense.id,
        "amount_paise": expense.amount_paise,
        "category_id": expense.category_id,
        "spent_on": expense.spent_on,
        "note": expense.note,
    }


@app.put("/expenses/{expense_id}")
def edit_expense(expense_id: int, data: ExpenseCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return expense_response(update_expense(db, user, expense_id, data))


@app.delete("/expenses/{expense_id}", status_code=204)
def remove_expense(expense_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    delete_expense(db, user, expense_id)


@app.post("/expenses/{expense_id}/restore")
def undo_delete(expense_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return expense_response(restore_expense(db, user, expense_id))