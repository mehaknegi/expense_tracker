from datetime import date, datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from pydantic import BaseModel, Field, field_validator


class ExpenseCreate(BaseModel):
    amount: Decimal = Field(gt=Decimal("0"), le=Decimal("100000"), decimal_places=2)
    category_id: int
    spent_on: date | None = Field(default=None, validate_default=True)
    note: str | None = Field(default=None, max_length=100)

    @field_validator("spent_on")
    @classmethod
    def set_or_validate_date(cls, value: date | None) -> date:
        today = datetime.now(ZoneInfo("Asia/Kolkata")).date()
        if value is None:
            return today
        if value > today:
            raise ValueError("spent_on cannot be in the future")
        return value